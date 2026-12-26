#!/bin/bash
# waits for Openverse's limit to clear, runs the spelling and people searches, then the older queued ones
until [ $(date +%s) -ge $1 ]; do sleep 20; done
python3 -u harvest_spellings.py 9000; echo "spelling run ended"
python3 -u harvest_phrases.py 7200; python3 -u harvest_phrases2.py 9000; echo "openverse runs ended"
