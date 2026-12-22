# Reset Settings

Package: `snap-settings-service`

## Idea

> Let an app reset settings to their defaults, such as for a "Reset to Defaults" button on a settings screen. Right now an app can only overwrite a setting with its default value. The value stays stored, so a default changed in a later app version does not reach the user. An app can reset a single setting or all settings of a scope at once. A reset works in every scope, including custom ones.

## Checks

- A reset removes the stored value. With a different default afterwards, `get` returns the new default.
- A single setting and a whole scope can be reset, in `defaults`, `ubiquitous` and a custom scope.
- The reset of a scope covers settings that were not accessed since launch, or its documentation states that it does not.
- Data in the same store that does not belong to a setting is unchanged.
- `SettingsService.Value` and publishers of a reset setting provide its default right after the reset.
- A custom `SettingsStore` that does not support a reset does not ignore it silently.
- Tests cover the reset without using `UserDefaults.standard` or iCloud.
