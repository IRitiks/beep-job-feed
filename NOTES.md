# Development Notes

## What Broke
City normalization was case-sensitive and did not handle aliases correctly.
Experience parsing returned the maximum instead of the minimum years.
Duplicate detection did not handle case differences or tracking parameters.

## What We Changed
Fixed case-insensitive city normalization and city aliases.
Updated experience parsing to return the minimum required years.
Improved duplicate detection and URL handling.
Implemented job search filters and the FastAPI GET `/jobs` endpoint.
Sorted search results by posting date, newest first.

## What We Threw Away
Removed no original tests or job data.
Did not add a database or frontend.