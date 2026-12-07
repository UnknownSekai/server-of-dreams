# Realtime (MagicOnion StreamingHub)

HTTP/2 + gRPC + MagicOnion StreamingHub frames on one long-lived bidirectional stream; used for multi-lives, circle chat and friend invitations. Written on `h2` directly: response headers must go out before any request body, and uvicorn buffers bodies.

| Module | |
|---|---|
| `framing.py` | gRPC frames, MagicOnion message shapes, LZ4 |
| `methods.py` | FNV1A32 method ids per hub |
| `dtos.py` | MessagePack-CSharp array DTOs |
| `state.py` | connections, seats, rooms, broadcasts |
| `hub.py` | handlers |
| `transport.py` | HTTP/2 + TLS server |
| `dispatcher.py` | frame -> handler, auth |

## Run

```bash
python realtime_main.py
```

Or in the API process with `realtime.auto_start: true`.

```yaml
realtime:
  host: 0.0.0.0
  port: 8443
  certfile: certs/realtime-cert.pem
  keyfile: certs/realtime-key.pem
  cert_hosts: ["rt.example.com", "192.168.1.50"]
  auto_start: false
```

- TLS needs both `certfile` and `keyfile`; neither = cleartext
- The client connects to `multi_real_time_server_url`

## Certificate

```bash
python -m scripts.generate_realtime_cert
python -m scripts.generate_realtime_cert --host lb-realtime.wds-stellarium.com --host rt.example.com --host 192.168.1.50
```

- No `openssl` binary needed
- Host defaults to `multi_real_time_server_url`; first `--host` is the CN
- SAN: every `--host` + `realtime.cert_hosts` + `localhost` + `127.0.0.1`
- Writes `certs/realtime-cert.pem` / `certs/realtime-key.pem` (or `certfile` / `keyfile`); RSA 4096, SHA-256, 365 days
- Options: `--host`, `--cert`, `--key`, `--days`, `--force`

With OpenSSL (`REPLACEME` = realtime domain or LAN IP):

```bash
openssl req -x509 -newkey rsa:4096 -nodes -sha256 \
  -keyout certs/realtime-key.pem -out certs/realtime-cert.pem -days 365 \
  -subj "/CN=REPLACEME" \
  -addext "subjectAltName=DNS:REPLACEME,DNS:localhost,IP:127.0.0.1"
```

## Protocol

- Method id: `FNV1A32(methodName)` as int32; bare name with `Async`; ids collide across hubs, so always pair with the hub
- Frame: `flag(1) + length(4, BE) + msgpack array`
  - `[MessageId, MethodId, args]`: client request / server response
  - `[MethodId, args]`: broadcast
  - `[-1, 0, nil]` (`93 ff 00 0c`): sent first; the client needs a frame after the headers or `ConnectAsync` fails
- Every request gets a response (void -> `nil`), or the client's `UniTask` never completes
- Compression: `[ExtType(98), block]` replaces large args, `[ExtType(99)]` large replies; decompress before flattening ext types
- Seats: during a game (`room.game_started`) a disconnect keeps the seat (`unbind`); otherwise leaving removes the member (`remove_member`) and broadcasts `OnLeaveAnyOne`. Only `IMultiLiveHub` owns seats
- Halls: `13` Gingaza (public), `21` team challenge, `11` / `12` / `14` / `15` others; max 4 members; public join returns a nil hall id

## DTO lengths

MessagePack-CSharp arrays indexed by `[Key(n)]`.

| DTO | Length |
|---|---|
| `MultiLiveCharacter` | 11 |
| `MultiLiveUser` | 14 |
| `CircleChat` | 11 |
| `CircleActivityLog` | 8 |
| `MultiLiveInvitation` | 13 |
| `MultiLiveCreatePrivateHallResult` | 5 |
| `MultiLiveJoinResult` | 6 |
| `MultiLiveFetchUsersResult` | 3 |

## Tests

```bash
python -m realtime.test_realtime
```

Two-player session over HTTP/2: private hall, key-code join, ready/decide, music and difficulty, game start, sync, exit, results, continue, leave, invitations, reconnect seats.

## Status

Verified with patched Android clients:
- TLS + ALPN `h2`; `make_session_jwt` tokens accepted, forged refused
- Private hall create/join, `OnJoin`, `FetchUsersAsync`, `OnReadyGroup`, `OnGoGame`
- `OnLotMusic`, difficulty sync, `ReadyGameAsync` -> `OnPlayGame`
- `SyncInGameStatusAsync`, `ExitGameAsync`, `OnExitAllGames` (MVP ids, 60 s result timer)
- `ContinuePlayAsync`

Not done:
- Chat history and circle activity log are in memory only
- `GetActivityLogsAsync` returns empty
- Invitations only reach friends whose id is a known account
- Invitation rank, trophies, icon frames are `0`
