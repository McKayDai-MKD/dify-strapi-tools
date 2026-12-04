# dify-strapi-tools

A [Dify](https://dify.ai) tool plugin that writes what your workflow generated **back into Strapi**.

Article skeleton, body, images, source links — pushed into your CMS as content entries instead
of being copy-pasted out of a chat window.

Works with [dify-workflows](https://github.com/McKayDai/dify-workflows), which contains the
matching content pipelines.

---

## Why this exists

A content-generation workflow has an awkward last mile. The model produces a structured
article — title, sections, image prompts, sources — and then somebody has to paste all of it
into the CMS by hand, field by field, image by image.

This plugin closes that gap. The workflow ends with a tool call, and the article appears in
Strapi as a draft.

One detail worth mentioning: LLMs like to wrap JSON in ` ```json ` fences no matter how clearly
you ask them not to. Every tool here strips those before parsing, so a stray fence doesn't fail
the whole run.

## How it fits together

```mermaid
flowchart LR
    A["Dify workflow<br/>article / images / translate"] -->|"tool call"| B["dify-strapi-tools<br/>save-article · save-content · save-images"]
    B -->|"POST /api/article-generateds"| C["Strapi"]
    B -->|"POST /api/text-to-images"| D["image prompt queue"]
    C --> E["editor reviews the draft"]
    D --> F["image generator fills url"]
    F --> C
    G["lookup-article / lookup-ai-agent"] -.->|"read back"| C
```

The `save-*` tools strip ` ```json ` fences before parsing — LLMs add them regardless of the
prompt, and a stray fence used to fail the whole run.

## Tools

| Tool | What it does |
|---|---|
| `save-article` | Creates the article entry: title, metadata, source links, plus the extracted image prompts |
| `save-article-content` | Writes the article body (sections, paragraphs) into the entry |
| `save-article-images` | Attaches the generated images to the article, in order |
| `lookup-article` | Finds an existing article by slug or title — for update flows rather than create |
| `lookup-ai-agent` | Reads the AI-agent configuration document, so prompts live in the CMS instead of the workflow |
| `extract-thinking-output` | Separates a reasoning model's thinking block from its answer |

## Requirements

**Dify** 1.4.3 or newer (Python 3.12 runner).

**Strapi** 4.x with two content types. The names are fixed by the plugin — you create them:

`api::article-generated.article-generated` — at minimum these fields:

| Field | Type |
|---|---|
| `title` | string |
| `slug` | uid |
| `body` | richtext |
| `sources` | json |
| `coverImage` | media (single) |
| `images` | media (multiple) |
| `status` | enumeration: `draft` / `published` |

`api::text-to-image.text-to-image` — the queue of image prompts:

| Field | Type |
|---|---|
| `prompt` | text |
| `article` | relation → article-generated |
| `url` | string (filled by your image generator) |

If your field names differ, adjust the payloads in `tools/*.py` — they are plain `requests`
calls, nothing clever.

## Install

From the Dify marketplace, search for **HShineTech**.

Or build it yourself:

```bash
pip install -r requirements.txt
dify plugin package ./ -o hshine-tech.difypkg
```

then upload the `.difypkg` in Dify → Plugins → Install from local package.

## Configure

Every tool takes two parameters at call time:

| Parameter | Meaning |
|---|---|
| `strapi_url` | Base URL of your Strapi, e.g. `https://cms.example.com` — no trailing slash needed |
| `strapi_token` | A Strapi API token with create/update permission on the two content types |

Pass them from the workflow's **Environment Variables** or **Start** node, and reference the
variables in the tool node. Do not paste the token into the YAML that you commit.

## Paired workflows

The pipelines that use these tools live in a separate repository:
**[dify-workflows](https://github.com/McKayDai/dify-workflows)** — article generation, polishing,
image prompts and a research brief.

## Limits

This is glue code written for one specific CMS schema, published because the pattern is more
useful than the code. It is not a general-purpose Strapi client: no pagination, no batch
endpoint, no schema introspection. If your content model is different, fork it — the tool
implementations are 40–80 lines each.

## License

MIT.
