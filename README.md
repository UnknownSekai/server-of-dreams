# Server of Dreams (夢のサーバー)
WIP private server for a certain EOSed mobile theatre idol rhythm game.

## Run
Requires PostgreSQL. Copy `config.example.yml` to `config.yml`.

```bash
pip install -r requirements.txt
python -m scripts.database_setup
python -m scripts.download_masterdata
python -m scripts.download_all_assets
python main.py
```

- Assets: [asset-of-dreams](https://github.com/Ryota537/asset-of-dreams)
- Migrations: [scripts/database_migration](scripts/database_migration/README.md)
- Realtime (multiplayer, circles): [realtime](realtime/README.md)
- [Changelog](CHANGELOG.md)

## Config

| Key | |
|---|---|
| `api_endpoint` | base URL sent to the client; keep the official URL when redirecting through `mitm_redirect_sirius_to_local` without a domain |
| `*_url` | `/api/Environment` URLs |
| `stamina_recovery_seconds` | seconds per stamina point |
| `local_assets` | serve bundles from `assets/` (else redirect to the official CDN); catalogs are always local |
| `grant_music_tickets` | new/imported accounts get 100000 song tickets (item 130001) |
| `realtime` | see [realtime](realtime/README.md) |

`constants.yml`:

| Key | |
|---|---|
| `rank_xp_per_stamina` | player-rank XP per stamina spent |
| `lesson_star_points` / `lesson_rank_xp` | lesson clear rewards |
| `course_free_attempts` | free music-course attempts per day (client `MusicCourseDailyFreePlayLimit`) |
| `waive_missing_course_tickets` | start a course run without the entry-fee item |
| `unlimited_attempts` | ignore daily/attempt limits |

## Features
✅ Done · 🚧 WIP · ❌ No

| Feature | | Feature | |
|---|:--:|---|:--:|
| Registration, tutorial & account import | ✅ | Character upgrades (level/awaken/sense/talent) | ✅ |
| Master data & asset serving | ✅ | Star-rank rewards | ✅ |
| Friends & inbox | ✅ | Accessory upgrades | ✅ |
| Gacha (pickup + reroll) | ✅ | Actor side stories | ✅ |
| Live play & scoring | ✅ | Episodes & read rewards | ✅ |
| Live drops (date-windowed) | ✅ | Missions & character missions | ✅ |
| Olivier SP Rate | ✅ | Anthology & auditions | ✅ |
| Stella / Olivier unlocks | ✅ | Comics & theater/MV records | ✅ |
| Song & chart purchases | ✅ | Customization & profile | ✅ |
| Shops & market | ✅ | Photos & albums | ✅ |
| Lessons & music courses | ✅ | Service-end date extension | ✅ |
| Player-rank XP & stamina | ✅ | Daily limit resets | ✅ |
| Music bookmarks | ✅ | **Multiplayer (co-op, circles, Theater League)** | **🚧** |
| Poster (levels/breaks/stories) | ❌ | Login bonuses | ❌ |
| Live events & rankings | ❌ | Mission Pass | ❌ |
| Roulette | ❌ | Flash sale | ❌ |
| Triple-cast parties | ❌ | Banners | ❌ |
| Friend-invitation missions | ❌ | Player rating history | ❌ |
| External payments | ❌ | | |

## Todo
- Player rating history log
- Player rank calculations (live end)
- Senses voice ids (live start)
- Episodes (verify unlocked)
- Missions

Backburner:
- `GET /api/Circles/Invited` -> `[]`
- `POST /api/Home/CheckReceiveLoginBonus`
- `POST /api/FriendInvitation/Update` (friend invitation mission)

Not planned: `POST /api/Home/CheckEexternalPayment`

## Help wanted
Open an issue:
- Login bonus and banner data (not in master data; maybe asset bundles)

## Credits
All contributors, plus:
- [t-wy](https://github.com/t-wy): user ID hashing
- [wds-sirius/Adv-Resource](https://github.com/wds-sirius/Adv-Resource): episode data (`_data/episodes/`)
- [asset-of-dreams](https://github.com/Ryota537/asset-of-dreams): archived game assets
- [Alehero](https://github.com/Alehero/yumesute-preservation-server): some features
- [ulong32](https://github.com/Alehero/yumesute-preservation-server/issues/1): Olivier SpRate math
