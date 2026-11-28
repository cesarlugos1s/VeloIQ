#!/bin/bash
set -e

echo "Deploying website to GitHub Pages..."

# Stage the website (this repo plus the extension packages' pages), see stage-website.sh
bash "$(dirname "$0")/stage-website.sh" /tmp/veloiq-website-deploy

# The extension packages' websites that stage-website.sh pulled in (their pages are copied below only if present)
AD_WEBSITE="../Advanced_development_extension/website"
IH_WEBSITE="../Integration_hub_extension/website"

# Switch to gh-pages, always return to main on exit
git checkout gh-pages
trap "git checkout -f main" EXIT

# Sync with remote before making changes
git pull origin gh-pages --no-rebase --quiet

# Copy only website files (never the whole working tree)
cp /tmp/veloiq-website-deploy/index.html .
cp /tmp/veloiq-website-deploy/showcase.html .
cp /tmp/veloiq-website-deploy/pricing.html .
cp /tmp/veloiq-website-deploy/contact.html .
cp /tmp/veloiq-website-deploy/thank-you.html .
cp /tmp/veloiq-website-deploy/solutions.html .
cp /tmp/veloiq-website-deploy/enterprise-extensions.html .
cp /tmp/veloiq-website-deploy/enterprise-extensions-showcase.html .
cp /tmp/veloiq-website-deploy/styles.css .
cp /tmp/veloiq-website-deploy/analytics.js .
find /tmp/veloiq-website-deploy -maxdepth 1 \
  \( -name "*.png" -o -name "*.jpg" -o -name "*.jpeg" -o -name "*.gif" -o -name "*.webp" -o -name "*.svg" \) \
  -exec cp {} . \;
# Showcase image assets (organized subdirectory)
rm -rf showcase-assets
cp -r /tmp/veloiq-website-deploy/showcase-assets .
# Enterprise Extensions showcase videos/posters (organized subdirectory)
rm -rf enterprise-extensions-assets
cp -r /tmp/veloiq-website-deploy/enterprise-extensions-assets .
# VeloIQ suite infographic(s) (organized subdirectory)
rm -rf VeloIQ-suite-assets
cp -r /tmp/veloiq-website-deploy/VeloIQ-suite-assets .
# Advanced Development pages (pulled from the sibling repo above, if present)
if [ -d "$AD_WEBSITE" ]; then
  cp /tmp/veloiq-website-deploy/advanced-development.html .
  cp /tmp/veloiq-website-deploy/advanced-development-showcase.html .
  cp /tmp/veloiq-website-deploy/advanced-development-llms.txt .
  rm -rf advanced-development-assets
  cp -r /tmp/veloiq-website-deploy/advanced-development-assets .
fi

# Integration Hub pages (pulled from the sibling repo above, if present)
if [ -d "$IH_WEBSITE" ]; then
  cp /tmp/veloiq-website-deploy/integration-hub.html .
  cp /tmp/veloiq-website-deploy/integration-hub-showcase.html .
  cp /tmp/veloiq-website-deploy/integration-hub-llms.txt .
  rm -rf integration-hub-assets
  cp -r /tmp/veloiq-website-deploy/integration-hub-assets .
fi

# Stage only website files
git add index.html showcase.html pricing.html contact.html thank-you.html solutions.html enterprise-extensions.html enterprise-extensions-showcase.html styles.css analytics.js showcase-assets enterprise-extensions-assets "VeloIQ-suite-assets"
if [ -d "$IH_WEBSITE" ]; then
  git add integration-hub.html integration-hub-showcase.html integration-hub-llms.txt integration-hub-assets
fi
if [ -d "$AD_WEBSITE" ]; then
  git add advanced-development.html advanced-development-showcase.html advanced-development-llms.txt advanced-development-assets
fi
find . -maxdepth 1 \( -name "*.png" -o -name "*.jpg" -o -name "*.jpeg" -o -name "*.gif" -o -name "*.webp" -o -name "*.svg" \) -exec git add {} \;

# Commit only if there are changes
if git diff --cached --quiet; then
  echo "No changes to deploy."
else
  git commit -m "Update website $(date '+%Y-%m-%d %H:%M')"
  git push origin gh-pages
  echo "Done. Site will update at veloiq.dev in ~30 seconds."
fi

# Cleanup
rm -rf /tmp/veloiq-website-deploy
