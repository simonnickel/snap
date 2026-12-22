# Retry

Package: `snap-foundation`

## Idea

> Add a way to retry an async operation that fails, such as a network request. The caller sets how often it is tried and how long to wait in between. The wait can grow with each attempt.

## Draft

> ## Goal
>
> An async operation that fails can be tried again, up to a number of attempts and with a wait in between.
>
> ## Motivation
>
> A network request often fails for a short time only. Each app writes its own loop to try again.
>
> ## Requirements
>
> - The caller sets the maximum number of attempts.
> - The wait between attempts is constant or grows with each attempt.
> - When all attempts fail, the caller gets the last error.
> - Cancelling the task stops the retry.

## Task

> # Task: Retry
>
> ## Goal
>
> An async operation that fails can be tried again, up to a number of attempts and with a wait in between.
>
> ## Motivation
>
> A network request often fails for a short time only. Each app writes its own loop to try again.
>
> ## Requirements
>
> - The caller sets the maximum number of attempts. The operation runs at least once, whatever number is given.
> - The wait between attempts is constant or grows with each attempt, up to a maximum. There is no wait after the last attempt.
> - When all attempts fail, the caller gets the last error.
> - The caller can limit which errors are retried, as decided in `### Which errors are retried?`.
> - Cancelling the task ends the retry right away, also during a wait, and no further attempt starts.
> - An operation started on an actor, such as the main actor, stays on it.
> - Tests cover each requirement without waiting in real time.
>
> ## Decisions
>
> ### Which errors are retried?
>
> - **Source**: user
> - **Options**:
>   - Every error.
>   - Every error by default, and the caller can limit them.
>   - Only errors the caller names.
> - **Choice**: Every error by default, and the caller can limit them.
> - **Reason**: Some errors do not go away by trying again, such as a missing file. The package cannot know which, and the common case stays short.
