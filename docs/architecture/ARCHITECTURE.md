# Architecture

# Introduction
In this file, we outline the project structure and provide explanations for any unfamiliar folders

```
├── api/
│   └── v1/
│       ├── account/
│       │   ├── api_views/
│       │   ├── migrations/
│       │   ├── serializers/
│       │   ├── tests/
│       │   └── urls/
│       │
│       └── core/
│           ├── album/
│           │   ├── api_views/
│           │   ├── migrations/
│           │   ├── serializers/
│           │   └── urls/
│           │
│           ├── artist/
│           │   ├── api_views/
│           │   ├── migrations/
│           │   ├── serializers/
│           │   └── urls/
│           │
│           ├── playlist/
│           │   ├── api_views/
│           │   ├── migrations/
│           │   ├── serializers/
│           │   └── urls/
│           │
│           └── track/
│               ├── api_views/
│               ├── migrations/
│               ├── serializers/
│               └── urls/
│
├── config/
│   └── envs/
├── docs/
│   └── authentication/
├── requirements/
└── utils/
```

# Architecture Description
 - **api/**: Placement of endpoints
 - **v1**: Beta version
 - **core**: Location of the remaining endpoints
 - **config**: Project settings
 - **docs**: Project description
 - **requirements**: Project requirements
 - **utils**: Location of auxiliary files
