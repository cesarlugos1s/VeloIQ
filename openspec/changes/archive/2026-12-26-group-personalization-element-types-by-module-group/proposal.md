**Status: proposed on 2026-12-26, not approved. Nothing is implemented.**

## Why

The Explore and Map tabs of the Personalization Console group element types only into Behaviour, User Interface, Answers and data and Access. That does not show which package and licence group each type belongs to. This change groups them by licence group, keeping the two sides of the Map.

## What Changes

- Explore groups element types by licence module group, in place of Behaviour, User Interface, Answers and data and Access.
- The Map keeps User Interface on the right and the rest on the left, grouped by module group on each side.
- Journey steps becomes a Behaviour type, in Advanced Development, so it sits with Journeys on the left.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `capabilities/personalization_console/personalization-console`: gains the feature `features/group-personalization-element-types-by-module-group`.
- `features/map-personalizations-of-a-model-or-module`: 
- `features/explore-personalizations-by-model-module-and-application`: 

## Impact

Advanced Development, IQVigilant, Integration Hub and Enterprise each need a change to declare the module group of their element types.
