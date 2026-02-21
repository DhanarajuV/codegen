#!/usr/bin/env python3
"""
AI Code Generator - Creates and modifies Spring Boot and React applications
Uses Claude Opus for intelligent code generation
"""

import os
import json
import logging
from pathlib import Path
from anthropic import Anthropic

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/Users/dhanaraju.vasireddy/Documents/playground/code/generator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration
GENERATED_DIR = Path("/Users/dhanaraju.vasireddy/Documents/playground/generated")
API_KEY = os.getenv("ANTHROPIC_API_KEY")  # Set via: export ANTHROPIC_API_KEY=your-key

class CodeGenerator:
    def __init__(self):
        if not API_KEY:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        self.client = Anthropic(api_key=API_KEY)
        self.conversation_history = []
        self.current_project = None
        
    def generate_project(self, description: str, project_name: str, project_type: str):
        """Generate a new project from description"""
        try:
            logger.info(f"Starting project generation: {project_name} ({project_type})")
            self.current_project = project_name
            project_path = GENERATED_DIR / project_name
            
            system_prompt = self._get_system_prompt(project_type)
            
            prompt = f"""Create a {project_type} project with the following requirements:

{description}

Project name: {project_name}

Provide the complete file structure and code. Format your response as:

FILE: path/to/file.ext
```language
file content here
```

FILE: path/to/another/file.ext
```language
another file content
```

Include all necessary files (source code, config files, README, etc.)"""

            logger.info("Calling Claude API...")
            response = self._call_claude(system_prompt, prompt)
            logger.info(f"Received response: {len(response)} characters")
            
            # Parse and create files
            logger.info("Parsing and creating files...")
            files_created = self._parse_and_create_files(response, project_path)
            
            print(f"\n✅ Project '{project_name}' created successfully!")
            print(f"📁 Location: {project_path}")
            print(f"📄 Files created: {len(files_created)}")
            for file in files_created:
                print(f"   - {file}")
            
            logger.info(f"Project generation completed: {len(files_created)} files created")
            return project_path
            
        except Exception as e:
            logger.error(f"Project generation failed: {str(e)}", exc_info=True)
            print(f"\n❌ Error: {str(e)}")
            print(f"Check log file: /Users/dhanaraju.vasireddy/Documents/playground/code/generator.log")
            return None
    
    def modify_project(self, modification_request: str):
        """Modify existing project based on request"""
        if not self.current_project:
            print("❌ No active project. Generate a project first.")
            return
        
        project_path = GENERATED_DIR / self.current_project
        
        # Read current project structure
        current_files = self._read_project_files(project_path)
        
        prompt = f"""Current project structure:

{current_files}

Modification request:
{modification_request}

Provide the updated or new files needed. Use the same format:

FILE: path/to/file.ext
```language
updated content
```

Only include files that need to be created or modified."""

        system_prompt = "You are an expert software developer. Modify existing code carefully, maintaining consistency and best practices."
        
        response = self._call_claude(system_prompt, prompt)
        
        # Parse and update files
        files_modified = self._parse_and_create_files(response, project_path)
        
        print(f"\n✅ Project '{self.current_project}' modified successfully!")
        print(f"📄 Files modified/created: {len(files_modified)}")
        for file in files_modified:
            print(f"   - {file}")
    
    def build_and_run(self):
        """Generate build and run instructions"""
        if not self.current_project:
            print("❌ No active project.")
            return
        
        project_path = GENERATED_DIR / self.current_project
        
        prompt = f"""For the project at {project_path}, provide:
1. Build commands
2. Run commands
3. Any prerequisites or setup needed

Be specific and ready to execute."""

        system_prompt = "You are a DevOps expert. Provide clear, executable commands."
        
        response = self._call_claude(system_prompt, prompt)
        
        print("\n🔧 Build & Run Instructions:")
        print(response)
    
    def _get_system_prompt(self, project_type: str) -> str:
        """Get system prompt based on project type"""
        base = "You are an expert software developer specializing in creating production-ready applications."
        
        if "spring" in project_type.lower():
            return f"{base} You excel at Spring Boot applications with clean architecture, proper dependency injection, and RESTful APIs."
        elif "react" in project_type.lower():
            return f"{base} You excel at React applications with modern hooks, component composition, and best practices."
        else:
            return base
    
    def _call_claude(self, system_prompt: str, user_prompt: str) -> str:
        """Call Claude API"""
        try:
            messages = [{"role": "user", "content": user_prompt}]
            
            logger.info(f"API call - System prompt length: {len(system_prompt)}, User prompt length: {len(user_prompt)}")
            
            response = self.client.messages.create(
                model="claude-opus-4-20250514",
                max_tokens=8000,
                system=system_prompt,
                messages=messages
            )
            
            result = response.content[0].text
            logger.info(f"API response received - Length: {len(result)}, Stop reason: {response.stop_reason}")
            
            if response.stop_reason == "max_tokens":
                logger.warning("⚠️  Response was truncated due to max_tokens limit!")
                print("\n⚠️  WARNING: Response was cut off. Generation may be incomplete.")
                print("Consider breaking this into smaller requests or increasing max_tokens.")
            
            return result
            
        except Exception as e:
            logger.error(f"API call failed: {str(e)}", exc_info=True)
            raise
    
    def _parse_and_create_files(self, response: str, project_path: Path) -> list:
        """Parse Claude's response and create files"""
        files_created = []
        lines = response.split('\n')
        
        current_file = None
        current_content = []
        in_code_block = False
        
        logger.info(f"Parsing response with {len(lines)} lines")
        
        try:
            for i, line in enumerate(lines):
                if line.startswith('FILE:'):
                    # Save previous file if exists
                    if current_file and current_content:
                        self._write_file(project_path / current_file, '\n'.join(current_content))
                        files_created.append(current_file)
                        logger.info(f"Created file: {current_file}")
                    
                    # Start new file
                    current_file = line.replace('FILE:', '').strip()
                    current_content = []
                    in_code_block = False
                    
                elif line.startswith('```'):
                    in_code_block = not in_code_block
                    
                elif in_code_block and current_file:
                    current_content.append(line)
            
            # Save last file
            if current_file and current_content:
                self._write_file(project_path / current_file, '\n'.join(current_content))
                files_created.append(current_file)
                logger.info(f"Created file: {current_file}")
            
            logger.info(f"Successfully parsed and created {len(files_created)} files")
            
        except Exception as e:
            logger.error(f"Error parsing files: {str(e)}", exc_info=True)
            raise
        
        return files_created
    
    def _write_file(self, file_path: Path, content: str):
        """Write content to file, creating directories as needed"""
        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content)
            logger.debug(f"Wrote {len(content)} bytes to {file_path}")
        except Exception as e:
            logger.error(f"Failed to write file {file_path}: {str(e)}")
            raise
    
    def _read_project_files(self, project_path: Path) -> str:
        """Read all files in project for context"""
        if not project_path.exists():
            return "Project not found"
        
        files_content = []
        for file_path in project_path.rglob('*'):
            if file_path.is_file() and not any(skip in str(file_path) for skip in ['.git', 'node_modules', 'target', '.class']):
                try:
                    rel_path = file_path.relative_to(project_path)
                    content = file_path.read_text()
                    files_content.append(f"FILE: {rel_path}\n```\n{content}\n```\n")
                except:
                    pass
        
        return '\n'.join(files_content[:20])  # Limit to first 20 files to avoid token limits


def main():
    """Interactive CLI"""
    print("🚀 AI Code Generator")
    print("=" * 50)
    
    generator = CodeGenerator()
    
    while True:
        print("\nOptions:")
        print("1. Generate new project")
        print("2. Modify current project")
        print("3. Build & Run instructions")
        print("4. Switch project")
        print("5. Exit")
        
        choice = input("\nChoice: ").strip()
        
        if choice == "1":
            project_type = input("Project type (spring-boot/react): ").strip()
            project_name = input("Project name: ").strip()
            description = input("Describe what you want to build: ").strip()
            
            generator.generate_project(description, project_name, project_type)
            
        elif choice == "2":
            modification = input("What would you like to modify? ").strip()
            generator.modify_project(modification)
            
        elif choice == "3":
            generator.build_and_run()
            
        elif choice == "4":
            project_name = input("Project name to switch to: ").strip()
            generator.current_project = project_name
            print(f"✅ Switched to project: {project_name}")
            
        elif choice == "5":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice")


if __name__ == "__main__":
    main()
