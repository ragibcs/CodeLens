"""Application service for orchestrating repository scanning and target manifest preparation."""

import uuid
from pathlib import Path

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.scan_target import ScannedFile, ScanTarget, ScanType
from app.domain.ports.repository_fetcher import (
    RepositoryFetcherPort,
    RepositoryTooLargeError,
)
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.persistence.models.review_job import (
    JobStatus,
    ReviewJob,
    TriggerType,
)
from app.infrastructure.persistence.models.scan_manifest import ScanManifest
from app.infrastructure.scanning.language_detector import LanguageDetector

logger = structlog.get_logger("application.scan_service")


class ScanService:
    """Service handling workspace cloning, file scanning, language detection, and target manifest generation."""

    def __init__(
        self,
        db_session: AsyncSession,
        fetcher: RepositoryFetcherPort,
        detector: LanguageDetector | None = None,
        settings: Settings | None = None,
    ) -> None:
        self._db = db_session
        self._fetcher = fetcher
        self._detector = detector or LanguageDetector()
        self._settings = settings or get_settings()

    async def prepare_scan_target(
        self,
        job_id: uuid.UUID,
        installation_token: str,
        clone_url: str,
        base_sha_override: str | None = None,
    ) -> ScanTarget:
        """Executes repository scan workflow and persists normalized target manifest."""
        # 1. Fetch ReviewJob
        job = await self._db.get(ReviewJob, job_id)
        if job is None:
            raise ValueError(f"ReviewJob {job_id} not found.")

        job.status = JobStatus.CLONING
        await self._db.flush()

        is_pr_scan = job.trigger_type == TriggerType.PR or job.pr_number is not None
        scan_type = ScanType.PR_DIFF if is_pr_scan else ScanType.FULL_REPOSITORY

        workspace_path: Path | None = None

        try:
            # 2. Clone/Fetch Repository Workspace
            workspace_path = await self._fetcher.clone_or_update(
                installation_token=installation_token,
                clone_url=clone_url,
                commit_sha=job.commit_sha,
                job_id=job.id,
                base_sha=base_sha_override,
            )

            job.status = JobStatus.STATIC_ANALYSIS
            await self._db.flush()

            scanned_files: list[ScannedFile] = []
            total_lines = 0
            total_size_bytes = 0

            # 3. Target File Selection
            if scan_type == ScanType.PR_DIFF:
                base_sha = base_sha_override or "HEAD~1"
                target_paths, hunks_map = await self._fetcher.get_changed_files(
                    workspace_path, base_sha, job.commit_sha
                )
            else:
                target_paths = await self._fetcher.list_all_files(workspace_path)
                hunks_map = {}

            # Check total target file count guardrail
            if len(target_paths) > self._settings.SCAN_MAX_FILE_COUNT:
                raise RepositoryTooLargeError(
                    f"Selected target files count ({len(target_paths)}) exceeds max limit of {self._settings.SCAN_MAX_FILE_COUNT}",
                    measured_val=len(target_paths),
                    limit_val=self._settings.SCAN_MAX_FILE_COUNT,
                )

            # 4. Read File Contents & Detect Languages
            for rel_path in target_paths:
                try:
                    content = await self._fetcher.read_file(
                        workspace_path, rel_path, max_bytes=self._settings.SCAN_MAX_FILE_SIZE_BYTES
                    )
                except (RepositoryTooLargeError, FileNotFoundError, ValueError) as e:
                    logger.warning("Skipping file during scan", path=rel_path, reason=str(e))
                    continue

                # Skip binary files containing null bytes
                if "\x00" in content:
                    logger.debug("Skipping binary file", path=rel_path)
                    continue

                language = self._detector.detect_language(rel_path, content)
                lines_count = len(content.splitlines())
                size_bytes = len(content.encode("utf-8"))
                diff_hunks = hunks_map.get(rel_path, [])

                scanned_files.append(
                    ScannedFile(
                        file_path=rel_path,
                        language=language,
                        content=content,
                        is_changed=True,
                        size_bytes=size_bytes,
                        lines_count=lines_count,
                        diff_hunks=diff_hunks,
                    )
                )

                total_lines += lines_count
                total_size_bytes += size_bytes

            # 5. Build Aggregate ScanTarget
            scan_target = ScanTarget(
                job_id=job.id,
                repository_id=job.repository_id,
                commit_sha=job.commit_sha,
                base_sha=base_sha_override,
                pr_number=job.pr_number,
                scan_type=scan_type,
                files=scanned_files,
                total_files=len(scanned_files),
                total_lines=total_lines,
                total_size_bytes=total_size_bytes,
            )

            # 6. Persist ScanManifest
            manifest_record = ScanManifest(
                review_job_id=job.id,
                organization_id=job.organization_id,
                repository_id=job.repository_id,
                commit_sha=job.commit_sha,
                scan_type=scan_type.value,
                total_files=scan_target.total_files,
                total_lines=scan_target.total_lines,
                total_size_bytes=scan_target.total_size_bytes,
                manifest_data=scan_target.to_dict(),
            )
            self._db.add(manifest_record)
            await self._db.commit()

            logger.info(
                "Scan target manifest generated and persisted successfully",
                job_id=str(job.id),
                scan_type=scan_type.value,
                total_files=scan_target.total_files,
                total_lines=scan_target.total_lines,
            )

            return scan_target

        finally:
            # 7. Guaranteed per-job workspace cleanup
            if workspace_path:
                await self._fetcher.cleanup_workspace(workspace_path)
