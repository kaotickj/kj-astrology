# Project standing instructions

- Work on dev or feature branches; preserve main until review and tests pass.
- Independently reconstruct functionality from the supplied RF Astro and RFInterp documentation; never redistribute their executable code, fonts, help files, or interpretation database absent verified rights.
- Use public-domain historical editions for interpretive content. Every record must identify author, title, edition/year, chapter or page, exact source URL, jurisdiction and public-domain basis. Verify the passage before paraphrasing; identify editorial adaptations. Do not attribute unsupported claims.
- Keep astronomical calculations distinct from symbolic interpretation. Do not provide medical predictions or present astrology as scientifically validated.
- Record calculation engine, zodiac, house system, UTC instant and coordinates. Never silently substitute house systems or ephemerides.
- Test numerical results against independent references before release; test boundary conditions and chart rendering. No release until dependency license compliance is verified.

- Project code is AGPL-3.0-only; use the free AGPL Swiss Ephemeris route. Preserve third-party notices and supply corresponding source and build instructions with distributions as required. Verify Qt/PySide6 module licensing and packaging obligations before releasing binaries. Keep historical public-domain material and dependency notices separately attributed. No commercial licensing expenditure without explicit authorization.

- Increment the canonical version in pyproject.toml for each PR that changes application source, runtime dependencies or Linux installer inputs. Verify Debian package version ordering against main before merging; never distribute different application builds with the same package version. Update installer examples for the new version and build from merged main. Do not rely on users forcing reinstalls.
