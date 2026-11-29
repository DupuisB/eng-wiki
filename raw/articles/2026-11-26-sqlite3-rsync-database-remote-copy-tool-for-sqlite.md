---
title: 'sqlite3_rsync: Database Remote-Copy Tool For SQLite'
url: https://simonwillison.net/2026/Nov/26/sqlite3-rsync/
published: '2026-11-26'
source: Simon Willison
tier: 1
---

26th November 2026 - Link Blog

**[sqlite3\_rsync: Database Remote-Copy Tool For SQLite](https://www.sqlite.org/rsync.html)**. This additional SQLite tool has been around for a while now - it was added as "experimental" [in SQLite 3.47.0 in October 2024](https://www.sqlite.org/releaselog/3_47_0.html) and enhanced in [SQLite 3.50.0 in May 2025](https://www.sqlite.org/releaselog/3_50_0.html). It was only today that I understood one of its most attractive characteristics.

Normally, if you want to grab a snapshot copy of a SQLite database, you need to use either the [backup API](https://www.sqlite.org/backup.html) or [VACUUM INTO](https://www.sqlite.org/lang_vacuum.html#vacuuminto). In both cases you need enough disk space to create a duplicate copy of your database, so if you're on a small instance and you already use more than half of the available disk you are plain out of luck.

`sqlite3_rsync` can copy a snapshot of your database over an SSH connection to another machine, without first needing to create a full local copy!

It's also good for synchronizing an existing copy of a database without re-transmitting the entire thing over the network. It works in a similar way to regular rsync:

> The core idea behind the protocol is that the replica sends cryptographic hashes for pages or groups of pages over to the origin side. The origin sends back page content that differs, or requests finer-grain hashes if a multi-page hash does not match. If the origin and replica start out being vastly different, the total network bandwidth can exceed the size of the entire database, due to the overhead of exchanging hashes, but the excess bandwidth is not great - a few percent at most.

**Update**: Hah! Turns out [I wrote about this application of sqlite\_rsync](https://simonwillison.net/2024/Oct/4/sqlite-rsync/) back in October 2024 when the tool was first released.

## Recent articles

- [Code-driven AI illustrations are more useful than images from dedicated image models](/2026/Nov/28/code-driven-ai-illustrations/) - 28th November 2026
- [Three LLM inflection points in twelve months](/2026/Nov/24/llm-inflection-points/) - 24th November 2026
- [Ladybird's first alpha release](/2026/Nov/23/ladybird/) - 23rd November 2026
- [Running the full server-side Datasette Python app in the browser with service workers and Pyodide](/2026/Nov/17/datasette-lite/) - 17th November 2026
