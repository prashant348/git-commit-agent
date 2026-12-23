from commit_agent.git.analyzer import GitAnalyzer


def main():
    print("\n" + "=" * 45)
    print("          GIT COMMIT AGENT")
    print("=" * 45)

    try:
        analyzer = GitAnalyzer()

        print(f"\nRepository: {analyzer.get_repo_root()}")

        status = analyzer.get_git_status()

        print("\nGit Status:")
        print(f"  Staged:    {len(status['staged'])}")
        print(f"  Modified:  {len(status['modified'])}")
        print(f"  Untracked: {len(status['untracked'])}")
        print(f"  Deleted:   {len(status['deleted'])}")

        print("\nStaged Files:")

        for filename in status["staged"]:
            print(f"  - {filename}")

        print("\nDiff Statistics:")
        print(analyzer.get_diff_stats() or "  No staged changes.")

        print("\nRecent Commits:")

        for commit in analyzer.get_recent_commits():
            print(f"  - {commit}")

        print("\n" + "=" * 45)
        print("Git analysis completed.")
        print("=" * 45)

    except (RuntimeError, ValueError) as error:
        print(f"\nError: {error}")


if __name__ == "__main__":
    main()