from commit_agent.git.analyzer import GitAnalyzer
from commit_agent.explorer.codebase import CodebaseExplorer


def main():
    print("\n" + "=" * 50)
    print("              GIT COMMIT AGENT")
    print("=" * 50)

    try:
        analyzer = GitAnalyzer()

        explorer = CodebaseExplorer(
            analyzer.get_repo_root()
        )

        print(f"\nRepository: {analyzer.get_repo_root()}")

        # M1: Git Analysis
        status = analyzer.get_git_status()

        print("\n[1] GIT ANALYSIS")

        for category, files in status.items():
            print(f"{category.capitalize()}: {len(files)}")

        print("\nStaged Diff Statistics:")
        print(analyzer.get_diff_stats() or "No staged changes.")

        print("\nRecent Commits:")

        for commit in analyzer.get_recent_commits():
            print(f"  - {commit}")

        # M2: Codebase Exploration
        print("\n[2] CODEBASE EXPLORATION")

        files = explorer.list_files()

        print(f"Discovered source files: {len(files)}")

        print("\nStaged File Context:")

        for filename in status["staged"]:
            path = explorer.repo_path / filename

            if path.suffix.lower() not in explorer.SUPPORTED_EXTENSIONS:
                continue

            try:
                context = explorer.get_file_context(filename)

                print(f"\nFile: {context['path']}")
                print(f"Imports: {len(context['imports'])}")

                for imp in context["imports"]:
                    print(f"  {imp}")

            except (ValueError, OSError) as error:
                print(f"Could not inspect {filename}: {error}")

        print("\n" + "=" * 50)
        print("Analysis completed.")
        print("=" * 50)

    except (RuntimeError, ValueError) as error:
        print(f"\nError: {error}")


if __name__ == "__main__":
    main()