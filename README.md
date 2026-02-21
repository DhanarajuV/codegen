# AI Code Generator

Generate Spring Boot and React applications using Claude Opus AI.

## Setup

1. Install dependencies:
```bash
pip install anthropic
```

2. Set your Anthropic API key:
```bash
export ANTHROPIC_API_KEY=your-api-key-here
```

Get your API key from: https://console.anthropic.com/

3. Run the generator:
```bash
python code_generator.py
```

## Usage

### Generate a new project
1. Choose option 1
2. Enter project type: `spring-boot` or `react`
3. Enter project name (e.g., `my-api`)
4. Describe what you want to build

### Modify existing project
1. Choose option 2
2. Describe the changes you want

### Get build instructions
1. Choose option 3
2. Follow the provided commands

## Features

- ✅ Generates complete Spring Boot applications
- ✅ Generates complete React applications
- ✅ Iterative modifications - keep refining your project
- ✅ Automatic file structure creation
- ✅ Build and run instructions
- ✅ Organized output in `generated/` folder

## Example

```
Project type: spring-boot
Project name: todo-api
Description: Create a REST API for managing todos with CRUD operations, 
             use H2 database, include Swagger documentation
```

This will generate a complete Spring Boot project with:
- Controllers
- Services
- Repositories
- Entity models
- Configuration files
- pom.xml
- README

## Directory Structure

```
playground/
├── code/
│   └── code_generator.py    # This script
└── generated/
    ├── project1/             # Your generated projects
    ├── project2/
    └── ...
```

## Tips

- Be specific in your descriptions
- You can ask for modifications multiple times
- Each project is saved separately
- Use "Switch project" to work on different projects

Generates spring boot or react code base. Requires Anthropic API key
