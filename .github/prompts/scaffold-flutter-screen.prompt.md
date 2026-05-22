---
name: "Scaffold Flutter Screen"
description: "Generate a new Flutter screen with Riverpod provider, tablet/mobile responsive layout, and DressMi design conventions."
agent: agent
argument-hint: "Screen name and purpose, e.g. 'WardrobeGrid screen with category filter chips'"
---

Generate a complete Flutter screen for DressMi.

**Screen requested**: $input

## Requirements
Follow the DressMi Flutter conventions:

1. **File structure**: create files in `frontend/lib/features/<feature>/`
   - `screens/<ScreenName>Screen.dart`
   - `providers/<feature>_provider.dart` (if new state needed)
   - `widgets/<specific_widget>.dart` (extract reusable widgets)

2. **Responsive layout**:
   ```dart
   final isTablet = MediaQuery.of(context).size.width >= 600;
   // Tablet: NavigationRail (sidebar), wider content area
   // Mobile: NavigationBar (bottom), full-width content
   ```

3. **State management**: use `AsyncNotifierProvider` for data that comes from the API
   ```dart
   @riverpod
   class FeatureNotifier extends _$FeatureNotifier {
     @override
     Future<List<Model>> build() async { ... }
   }
   ```

4. **Metadata selection**: use `FilterChip` or `ChoiceChip` for category/colour/occasion/season — NEVER `TextField`

5. **API calls**: route through `ref.read(apiClientProvider)` — never use `http` package directly

6. **Generation counter** (if this screen relates to try-on): show `GenerationsRemainingWidget` in the AppBar

7. **AI disclaimer** (if this screen shows generated previews): include the disclaimer text from `AppStrings.aiDisclaimer`

## Output Structure
- `screens/<ScreenName>Screen.dart` — main screen widget
- `providers/<feature>_provider.dart` — Riverpod provider(s)
- Any extracted `widgets/` files
- Route registration snippet for `go_router`
