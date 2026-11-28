#!/bin/bash
# Stage the website exactly as it is published: this repository's pages plus the pages of the extension packages that are
# peers on this domain (Advanced Development, Integration Hub), renamed and with their links and pictures rewritten.
#
#   bash stage-website.sh [folder]      # default /tmp/veloiq-website-deploy
#
# deploy-website.sh uses it, and it is also how to see the site locally with the extension pages: the links to
# advanced-development.html and integration-hub.html only exist in the staged folder, not in website/.
set -e
STAGE="${1:-/tmp/veloiq-website-deploy}"

# Copy website files to temp
rm -rf $STAGE
cp -r website $STAGE
# Strip raw PNG frames — never deploy to gh-pages
rm -rf $STAGE/showcase-assets/demo-gif/frames

# Advanced Development is a separate repo, deployed as peer pages on this same
# domain (veloiq.dev/advanced-development.html) — pull its website/ content in
# and rename index/showcase to their published names to avoid colliding with
# this repo's own index.html/showcase.html.
AD_WEBSITE="../Advanced_development_extension/website"
if [ -d "$AD_WEBSITE" ]; then
  cp "$AD_WEBSITE/index.html" $STAGE/advanced-development.html
  cp "$AD_WEBSITE/showcase.html" $STAGE/advanced-development-showcase.html
  cp "$AD_WEBSITE/llms.txt" $STAGE/advanced-development-llms.txt
  rm -rf $STAGE/advanced-development-assets
  cp -r "$AD_WEBSITE/showcase-assets" $STAGE/advanced-development-assets
  # This repo's own showcase-assets/ dir already exists at gh-pages root, so
  # the AD assets are published under a distinctly-named sibling dir. Only the
  # SELF-referential links (AD's own showcase/index CTAs) get renamed here —
  # the shared nav's logo/#features/Showcase links intentionally keep pointing
  # at this repo's own index.html/showcase.html (same pattern as
  # enterprise-extensions.html's nav), so they must NOT be touched.
  sed -i \
    -e 's#showcase-assets/#advanced-development-assets/#g' \
    -e 's#href="showcase\.html" class="btn-primary"#href="advanced-development-showcase.html" class="btn-primary"#' \
    -e 's|href="showcase\.html#integrations"|href="advanced-development-showcase.html#integrations"|' \
    $STAGE/advanced-development.html
  sed -i \
    -e 's#showcase-assets/#advanced-development-assets/#g' \
    -e 's#href="index\.html" class="btn-primary">See All Features#href="advanced-development.html" class="btn-primary">See All Features#' \
    $STAGE/advanced-development-showcase.html
else
  echo "WARNING: $AD_WEBSITE not found — deploying without Advanced Development pages."
fi

# Integration Hub is also a separate repo, deployed as peer pages on this same
# domain (veloiq.dev/integration-hub.html), renamed the same way as Advanced Development.
IH_WEBSITE="../Integration_hub_extension/website"
if [ -d "$IH_WEBSITE" ]; then
  cp "$IH_WEBSITE/index.html" $STAGE/integration-hub.html
  cp "$IH_WEBSITE/showcase.html" $STAGE/integration-hub-showcase.html
  cp "$IH_WEBSITE/llms.txt" $STAGE/integration-hub-llms.txt
  rm -rf $STAGE/integration-hub-assets
  cp -r "$IH_WEBSITE/showcase-assets" $STAGE/integration-hub-assets
  # Raw frames of the demo video are never deployed.
  rm -rf $STAGE/integration-hub-assets/demo-video/frames $STAGE/integration-hub-assets/demo-video/processed
  # The hub pages use their own styles.css and analytics.js, which would collide with this site's: they are
  # not copied, and the pages use the framework site's (the hub-only rules are in this site's styles.css).
  sed -i \
    -e 's#showcase-assets/#integration-hub-assets/#g' \
    -e 's#href="showcase\.html"#href="integration-hub-showcase.html"#g' \
    -e 's#href="index\.html\#\([a-z]*\)"#href="integration-hub.html\#\1"#g' \
    -e 's#href="index\.html"#href="integration-hub.html"#g' \
    $STAGE/integration-hub.html $STAGE/integration-hub-showcase.html
else
  echo "WARNING: $IH_WEBSITE not found — deploying without Integration Hub pages."
fi

echo "Staged the website in $STAGE (open $STAGE/index.html, or: cd $STAGE && python3 -m http.server 8000)"
