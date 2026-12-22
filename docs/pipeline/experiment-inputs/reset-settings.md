# Reset Settings

Package: `snap-settings-service`

## Idea

> Let an app reset settings to their defaults, such as for a "Reset to Defaults" button on a settings screen. Right now an app can only overwrite a setting with its default value. The value stays stored, so a default changed in a later app version does not reach the user. An app can reset a single setting or all settings of a scope at once. A reset works in every scope, including custom ones.

## Draft

> ## Goal
>
> An app can reset its settings to their defaults, a single setting or all settings of a scope at once.
>
> ## Motivation
>
> A settings screen can offer a "Reset to Defaults" button. Right now an app can only overwrite a setting with its default value. The value stays stored, so a default changed in a later app version does not reach the user.
>
> ## Requirements
>
> - A reset removes the stored value instead of storing the default.
> - It works in every scope, including custom ones.
> - Views and publishers that observe a setting show its default right after the reset.

## Task

> # Task: Reset Settings
>
> ## Goal
>
> An app can reset its settings to their defaults, a single setting or all settings of a scope at once.
>
> ## Motivation
>
> A settings screen can offer a "Reset to Defaults" button. Right now an app can only overwrite a setting with its default value. The value stays stored, so a default changed in a later app version does not reach the user.
>
> ## Requirements
>
> - A reset removes the stored value instead of storing the default.
> - It works in every scope, including custom ones.
> - Resetting a scope covers all settings of the app in that scope, as decided in `### Which settings does the reset of a scope cover?`.
> - Data in the same store that does not belong to a setting stays unchanged.
> - `SettingsService.Value` and publishers of a reset setting provide its default right after the reset.
> - A custom `SettingsStore` that does not support a reset fails to compile instead of ignoring it.
> - Tests cover each requirement without using `UserDefaults.standard` or iCloud.
>
> ## Decisions
>
> ### Which settings does the reset of a scope cover?
>
> - **Source**: user
> - **Options**:
>   - All settings of the app, including ones not accessed since launch or stored by an earlier version of the package.
>   - Only the settings the service has accessed since launch.
> - **Choice**: All settings of the app.
> - **Reason**: A reset that skips some settings looks like a bug to the user. The service does not know which settings exist, so this accepts that the app may have to name them.
