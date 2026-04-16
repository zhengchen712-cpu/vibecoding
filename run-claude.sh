#!/bin/bash
export ANTHROPIC_BASE_URL="https://ark.cn-beijing.volces.com/api/coding"
export ANTHROPIC_API_KEY="2dab1b72-989e-494c-8f58-06b86464e9cd"
export ANTHROPIC_MODEL="doubao-seed-2.0-code"
export PATH="$HOME/.npm-global/bin:$PATH"
exec claude "$@"
