"""Typed Pydantic schemas for GitHub webhook event payloads."""


from pydantic import BaseModel, Field


class GithubUser(BaseModel):
    """GitHub user account payload."""

    id: int
    login: str
    avatar_url: str | None = None


class GithubRepository(BaseModel):
    """GitHub repository metadata payload."""

    id: int
    name: str
    full_name: str
    private: bool
    default_branch: str = "main"
    owner: GithubUser


class GithubPullRequestCommit(BaseModel):
    """Head/base commit ref payload."""

    sha: str
    ref: str


class GithubPullRequest(BaseModel):
    """GitHub pull request payload."""

    id: int
    number: int
    title: str
    state: str
    html_url: str
    user: GithubUser
    head: GithubPullRequestCommit
    base: GithubPullRequestCommit


class GithubInstallationRef(BaseModel):
    """GitHub App installation reference payload."""

    id: int


class GithubPullRequestEvent(BaseModel):
    """GitHub pull_request webhook event payload."""

    action: str  # opened, synchronize, closed, reopened
    number: int
    pull_request: GithubPullRequest
    repository: GithubRepository
    installation: GithubInstallationRef


class GithubPushCommit(BaseModel):
    """Commit item in a push event."""

    id: str
    message: str
    added: list[str] = Field(default_factory=list)
    removed: list[str] = Field(default_factory=list)
    modified: list[str] = Field(default_factory=list)


class GithubPushEvent(BaseModel):
    """GitHub push webhook event payload."""

    ref: str
    before: str
    after: str
    repository: GithubRepository
    pusher: GithubUser
    commits: list[GithubPushCommit] = Field(default_factory=list)
    installation: GithubInstallationRef


class GithubInstallationEvent(BaseModel):
    """GitHub installation webhook event payload."""

    action: str  # created, deleted, suspend, unsuspend
    installation: GithubInstallationRef
    repositories: list[GithubRepository] | None = None
