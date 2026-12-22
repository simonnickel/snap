# Logging Conventions

Repository: `snap`

## Idea

> Add conventions for logging, such as which level to use and what a message contains. The packages log in different ways, and the conventions only say to log an error before falling back to a safe value.

## Draft

> ## Goal
>
> The conventions state how code logs, so messages are consistent and useful when looking for a problem.
>
> ## Motivation
>
> The packages log in different ways, and the conventions only say to log an error before falling back to a safe value.
>
> ## Requirements
>
> - They state when to use which log level.
> - They state what a message contains.
> - They cover values that should not appear in a log, such as user data.
> - Only documentation changes.

## Task

> # Task: Logging Conventions
>
> ## Goal
>
> The conventions state how code logs, so messages are consistent and useful when looking for a problem.
>
> ## Motivation
>
> The packages log in different ways, and the conventions only say to log an error before falling back to a safe value.
>
> ## Requirements
>
> - They state when to use which log level, without a level that no rule covers.
> - They state what a message contains, so it can be understood without the code.
> - They state which values are logged as public, as decided in `### Which values are public in a log?`.
> - They are loaded in every project. What only applies to the suite, such as the `Logger` extension of `snap-foundation`, goes into the documentation of the suite.
> - The rule on logging in `swift.md` is not repeated or contradicted.
> - Only documentation changes. Code of the packages that does not follow the conventions is recorded in the TODO list.
>
> ## Decisions
>
> ### Which values are public in a log?
>
> - **Source**: user
> - **Options**:
>   - Keep the system default, which hides strings and objects outside of a debugger.
>   - Mark a value as public when it cannot contain user data.
>   - Mark every value as public.
> - **Choice**: Mark a value as public when it cannot contain user data.
> - **Reason**: With the default, a log from a device hides what is needed to find a problem, such as the name of a setting. Marking everything as public can expose user data.
