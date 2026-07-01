# Open Source Release Guide

## Repository Shape

Use this structure:

```text
opc-daily-review/
├── README.md
├── LICENSE
├── skill/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── scripts/opc_review.py
│   └── references/
├── examples/
│   └── sample-data.json
└── .gitignore
```

Keep personal records out of the repository.

## License

Use MIT for maximum reuse. Use Apache-2.0 if patent language matters. Do not include third-party proprietary assets unless licensed.

## Privacy Checklist

Before publishing:

- Search for names, phone numbers, addresses, API keys, OpenID, access tokens, and private diary content.
- Remove real income/customer details.
- Use fake sample data.
- Do not include screenshots with private messages.

## Release Positioning

Recommended title:

> OPC Daily Review: a local-first AI review skill for one-person companies.

Recommended tagline:

> Turn daily notes into warm reflections, weekly reports, and next actions.

## Public Claims

Avoid claiming guaranteed productivity, health, wealth, fortune, or psychological outcomes. Say "helps structure reflection" instead.
