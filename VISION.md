# Project vision

## The question

Snow and ice can make a short walk difficult or unsafe. For someone who uses a
wheelchair or cane, an uncleared sidewalk can block a trip entirely.

Plow the Sidewalks asks where Chicago could try city-run sidewalk plowing. The
goal is to help people explore the choices behind a pilot program. The maps
should make those choices easier to understand and discuss.

## Who it serves

The project is for residents, advocates, planners, and anyone interested in
access to Chicago's sidewalks. It also shows prospective employers how Ashley
Asmus uses Python, public data, maps, and design to explain a civic issue.

The original R app is part of that history. The Python version should retain
its direct voice, purple palette, and simple, hand-built feel.

## The experience

The story explains the data and the priorities behind sidewalk plowing. Plotly
maps and charts show how the results change when priorities change.

The explorer lets visitors adjust weights, view extra map layers, and draw a
possible zone with ipyleaflet. A Great Tables scorecard explains the result.
Visitors can download the numbers and the zone boundary.

The app should work on phones as well as larger screens. Someone using a
keyboard or screen reader should be able to explore priorities and results
without relying on map colors or pointer drawing. Text, tables, and area
selection are part of the main experience.

## Data people can understand

Every measure should explain what it counts, who it includes, and when it was
collected. The app should distinguish people, households, transit service, and
complaint reports.

Weights express a visitor's priorities. They do not prove that one zone is the
best choice. Estimates have limits, and complaint counts reflect who reports a
problem as well as where problems occur.

The methods page should explain these limits in plain English. The original
campaign proposal and the refreshed analysis should have clear dates.

## Code that is easy to return to

This is a focused visualization. Keep the files small enough to understand and
give each one a clear purpose. Use Polars for table work and Polars ST for
spatial calculations. Keep styles in CSS files that match the parts of the app.

Prepare the data before publishing the app. Test calculations with small
examples whose answers can be checked by hand. Add more tools or layers only
when they solve a clear problem.

Success means a visitor can understand the question, explore a zone, and read
the result. It also means the author can return months later, change a measure
or paragraph, refresh the data, and publish the work.
