# Scope and authorisation: CS-501 staging lab
Date: 31 December 2026
Tester: Atif Ilyas (intern)
Lab owner: Atif Ilyas (my own laptop)
Reviewer: Pending

## Purpose
Security assessment of a self-built, deliberately vulnerable staging copy
of a fictional lender (CS-501). All data is generated.

## Staging host
http://127.0.0.1:8080 (containers cs501-gateway and cs501-app)

## In scope
- Web: GET /, GET/POST /register, GET/POST /login, GET /logout,
  GET /borrowers, GET/POST /borrowers/<id>
- API: POST /api/register, POST /api/login, GET /api/me,
  GET /api/borrowers/<id>
- The app source code, database and logs in this repository

## Out of scope
- Any Ezitech system, portal or network
- Any real website, IP address or third-party service
- My router, home network and other devices
- The host OS and Docker itself
- Denial-of-service testing

## Rules of engagement
1. Test only the staging host above.
2. Testing window: 31 December 2026 to 28 January 2027.
3. Use generated data only. Never load real personal data.
4. Take a snapshot before testing and restore after destructive tests.
5. Record time, request, response and log line for each finding.
6. Stop if traffic reaches anything out of scope, or real data appears.
   Record it and tell the mentor.
7. Never expose the lab to the internet or the local network.

## Authorisation
I own this lab and authorise myself to test it within these limits.
This statement gives no permission to test any Ezitech or third-party system.

Signed: Atif Ilyas   Date: 31 December 2026