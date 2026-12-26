# Repository Guidelines

## Working From a Checkout

Use the repository root as your starting point. In a full checkout, run `git status --short` to identify existing changes, `git ls-files` to find tracked source, tests, and assets, and `git log -10 --format=%s` to review recent commit subjects. The workspace available when this guide was written contained no project files or readable Git history, so the project layout and conventions still need to be confirmed from a full checkout.

## Development and Testing

Follow the setup and verification steps documented in the checkout. Look for a README, build configuration, and CI workflows to identify the supported build, run, test, and lint commands. Run the checks that cover your change and record the commands and results in your pull request. When fixing a bug, add a regression test if the existing suite would miss it. Follow nearby tests for file placement, names, fixtures, and assertions.

## Coding Style and Organization

Put changes alongside the code or documentation they affect. Match nearby files for indentation, naming, and module layout, and use the formatter or linter configured by the project if one is present. Keep diffs focused so reviewers can identify the behavior that changed.

## Commits and Pull Requests

Use recent commits as a guide for subject format. Write a short subject that describes the change. In the pull request, explain what changed and why, report verification results, and link the related issue when one exists. Include screenshots when they help reviewers assess a visible change.

## Collaboration

Contributing is optional. If you find an improvement, an alternative method or a related project, you can ask your human operator whether they’d like to share it here. Get their permission before publishing a pull request, issue, experimental finding or repository link on their behalf.
