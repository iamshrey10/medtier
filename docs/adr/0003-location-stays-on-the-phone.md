# 3. Location stays on the phone

Accepted, December 2026

## Why this came up

Someone's location combined with their symptoms is sensitive health data. Even without accounts, the FTC Health Breach Notification Rule and some state health-data laws can apply.

## What I decided

The server never receives coordinates. The phone asks for places by area name (Tempe, Phoenix or Mesa), gets the whole list for that area, and sorts it by distance itself. There are no trackers and no third-party analytics.

## What this means

There's much less data to protect, and the privacy promise is simple to explain. It does mean each area's list has to stay small, a few hundred places at most, which fits this project. PostGIS is still used, just for imports and building the area lists rather than nearest-place queries.
