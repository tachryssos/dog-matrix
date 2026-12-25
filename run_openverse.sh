#!/bin/bash
# waits out Openverse's own limit (wall-clock, so sleep doesn't matter), then finishes both searches
until [ $(date +%s) -ge $1 ]; do sleep 30; done
python3 -u harvest_phrases.py 7200; python3 -u harvest_phrases2.py 9000; echo "openverse runs ended"
