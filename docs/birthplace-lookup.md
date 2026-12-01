# Birthplace lookup

Select **Find birthplace (online)** in the natal workspace. Search by city,
city and state/country, or supported postal code. Select the correct result
from the list, which shows the region, country, latitude, longitude and,
when available, an IANA timezone name. Selecting a result fills the existing
coordinate fields and time zone. Manual coordinate edits clear the selected-place label and its automatic zone; choose the correct zone manually.

The lookup is optional and requires internet access. Only the explicit
search string and standard HTTP request metadata are sent to Open-Meteo;
no name, date/time, saved chart or device location is transmitted by this
feature. No search history is stored. There is no API key or account required
for eligible noncommercial use. If the service is unavailable, enter coordinates
manually. The chart calculation itself remains offline.

The returned locations are approximate place coordinates, not a hospital
address or a historical location guarantee. Enter the birth date and local clock time using the calendar and AM/PM time controls. The selected IANA zone is resolved offline using Python zoneinfo and the installed IANA database, including recorded daylight-saving changes. Repeated times require explicit selection; skipped times are rejected. The resolved UTC instant and offset appear in the chart details. The location search does not transmit birth time or convert it remotely. IANA historical data may be incomplete, especially before 1970; verify historical civil-time rules independently. Linux requires system tzdata; Windows Python installations use the tzdata package.

## Attribution and terms

Location data is based on GeoNames, via Open-Meteo, under CC BY 4.0.
The application extracts and formats selected fields, and rounds displayed
coordinates to four decimals. The source data is not relicensed under AGPL.

- https://open-meteo.com/en/docs/geocoding-api
- https://open-meteo.com/en/terms
- https://www.geonames.org/
- https://creativecommons.org/licenses/by/4.0/

The hosted service is intended for eligible noncommercial/open-source use;
commercial deployments must verify service terms or provide another provider.
