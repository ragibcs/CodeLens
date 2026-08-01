import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import App from '../App';

describe('App Component', () => {
  it('renders the platform title successfully', () => {
    render(<App />);
    expect(screen.getByText('AI Code Review Platform')).toBeInTheDocument();
  });
});
