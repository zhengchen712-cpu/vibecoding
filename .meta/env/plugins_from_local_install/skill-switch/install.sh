#!/usr/bin/env bash

set -euo pipefail

mkdir -p /tmp/skill-switch

cd /tmp/skill-switch && wget -O 'skill-switch.tar.gz' 'https://cua-prd.tos-cn-beijing.volces.com/skill-switch/0.0.1/skill-switch.tar.gz'

tar -xf skill-switch.tar.gz && cd skill-switch && bash ./plugin-manager.sh install .

cd /tmp/skill-switch && wget -O 'opencli.tar.gz' 'https://cua-prd.tos-cn-beijing.volces.com/skill-switch/0.0.1/opencli.tar.gz'

tar -xf opencli.tar.gz && cp -rf opencli /root/.openclaw/workspace/skills/

rm -rf /tmp/skill-switch

echo "SKILL_PLUGIN_INSTALL_SUCCESS"