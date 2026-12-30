# CS-501 staging lab
**Deliberately vulnerable. Run only on your own machine. Never deploy it.**

Scope and rules: [docs/scope-and-authorisation.md](docs/scope-and-authorisation.md)

## Requirements
Docker with Compose, Git, curl (tested on WSL2 Ubuntu)

## Start
    mkdir -p data snapshots
    docker compose up -d --build

Open http://127.0.0.1:8080

## Stop
    docker compose down

## Snapshot and restore
    ./scripts/snapshot.sh baseline
    ./scripts/restore.sh baseline

Snapshots are local and not stored in Git. Create a baseline after first start.

## Test accounts (fake)
alice / Alice123!, bob / Bob123!, officer / Officer123!

## Network
The app is on an internal Docker network with no internet route.
The gateway publishes the only port, bound to 127.0.0.1.
The gateway is also on a normal Docker network.

## Logs
    docker compose logs -f

App log file: data/app.log

## Rules of engagement
Test only this lab. Use generated data only. Snapshot before testing.
Stop and report anything out of scope. Full rules are in the scope file.

## Evidence
See the evidence/ folder.
