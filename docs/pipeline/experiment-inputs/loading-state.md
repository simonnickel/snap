# Loading State

Package: `snap-core`

## Idea

> Add a view modifier that shows that the content of a view is loading. While loading, a progress indicator covers the content, and the content cannot be interacted with. The content keeps its size and state, and the change between both states can be animated.

## Draft

> ## Goal
>
> A view can show that its content is loading, with a progress indicator over the content.
>
> ## Motivation
>
> Swapping the content for a progress indicator loses its state, such as the scroll position, and makes the layout jump.
>
> ## Requirements
>
> - It is a view modifier that is switched on and off by a value.
> - The content keeps its size and state while loading.
> - The content cannot be interacted with while loading.
> - The change between both states can be animated.

## Task

> # Task: Loading State
>
> ## Goal
>
> A view can show that its content is loading, with a progress indicator over the content.
>
> ## Motivation
>
> Swapping the content for a progress indicator loses its state, such as the scroll position, and makes the layout jump.
>
> ## Requirements
>
> - It is a view modifier that is switched on and off by a value. Switched off, it changes nothing about the content, including a disabled state set outside of it.
> - The content keeps its size and state while loading. The indicator does not make a small view larger.
> - The content stays visible but dimmed while loading, as decided in `### How does the content look while loading?`.
> - The content cannot be interacted with while loading, by touch, keyboard or VoiceOver.
> - VoiceOver tells the user that the content is loading.
> - The change between both states can be animated by the caller.
> - Previews show a small view, a list and switching between both states.
>
> ## Decisions
>
> ### How does the content look while loading?
>
> - **Source**: user
> - **Options**:
>   - Visible but dimmed.
>   - Hidden, with only the indicator visible.
>   - Replaced by a placeholder, such as with `redacted(reason:)`.
> - **Choice**: Visible but dimmed.
> - **Reason**: The user keeps the context when existing content is reloaded. A placeholder only fits content that has not loaded yet.
