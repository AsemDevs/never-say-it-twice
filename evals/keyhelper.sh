#!/bin/sh
# apiKeyHelper for eval children only: prints the eval API key from the macOS keychain.
# The runner passes this script to each `claude -p` child via --settings, so the key is never in any
# environment, argument or file. This session never uses it and stays on the normal login.
exec security find-generic-password -s nsit-evals -w
