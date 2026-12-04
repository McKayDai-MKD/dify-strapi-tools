# Privacy

This plugin does not collect, transmit, or store any data on its own.

Every tool in this package sends requests **only** to the Strapi instance you configure
with `strapi_url`, authenticating with the `strapi_token` you provide. No telemetry, no
analytics, no third-party endpoints.

The `strapi_token` you enter is used for the duration of a single tool call and is not
persisted by the plugin. Store it in Dify's own credential handling, not in workflow YAML.

Because your content travels between Dify and your own CMS, retention and access control
are governed by your Strapi deployment, not by this plugin.
