# .NET macOS/iOS Bindings Skills

AI skills for creating .NET bindings for native Apple xcframeworks. These skills guide AI agents through the complete workflow: analyzing framework headers, generating C# binding projects, creating sample apps for runtime verification, and packaging as NuGet.

## Repository Structure

```
.agents/skills/                     # AI skills (auto-discovered by compatible tools)
├── macios-header-analysis/         # Analyze xcframework headers and dependencies
├── macios-binding-project/         # Generate .NET binding projects for xcframeworks
├── macios-binding-sample/          # Create sample apps to verify bindings at runtime
└── macios-nuget-packaging/         # Package bindings as NuGet for distribution
Frameworks/                         # Place native xcframeworks here
```

## Skills Overview

| Skill | Description |
|---|---|
| **macios-header-analysis** | Extracts API surface from ObjC/Swift headers: classes, protocols, enums, constants, blocks. Includes `analyze_dependencies.py` script for multi-framework dependency graphs. |
| **macios-binding-project** | Generates complete .NET binding projects (`.csproj`, `ApiDefinition.cs`, `StructsAndEnums.cs`) from xcframework analysis. Includes scaffolding scripts and reference docs for header translation and project configuration. |
| **macios-binding-sample** | Creates Mac Catalyst or iOS sample apps that exercise bound APIs to verify they work at runtime. Covers project setup, native framework referencing, and test patterns. |
| **macios-nuget-packaging** | Packages binding projects as NuGet with native framework embedding, multi-TFM support, versioning, and CI/CD pipeline configuration. |

## Getting Started

### 1. Add Your Frameworks

Place your `.xcframework` files in the `Frameworks/` directory:

```bash
cp -r /path/to/MyFramework.xcframework Frameworks/
```

### 2. Use the AI Prompt

Give the following prompt to your AI agent (GitHub Copilot, Claude Code, or any tool that supports `.agents/skills/`):

---

> **Sample Prompt:**
>
> Using the skills in this repository, create .NET bindings for all xcframeworks in the `Frameworks/` directory. Follow these steps:
>
> 1. Run the `analyze_dependencies.py` script from the `macios-header-analysis` skill on the `Frameworks/` directory to determine the dependency graph and build order.
> 2. For each xcframework (in dependency order), read all public headers to extract the full API surface — classes, protocols, enums, constants, and blocks.
> 3. Use the `macios-binding-project` skill to scaffold a binding project for each framework, then write the complete `ApiDefinition.cs` and `StructsAndEnums.cs` based on the extracted API surface.
> 4. Add inter-project references matching the dependency chain.
> 5. Build all binding projects and fix any compilation errors.
> 6. Use the `macios-binding-sample` skill to create a Mac Catalyst test app that exercises APIs from every bound framework — testing at least one enum, one constant, one static property, one constructor, and one instance method per framework.
> 7. Build and run the test app to verify all bindings work at runtime.

---

### 3. Review the Output

The AI will generate:
- A binding project per framework (under a solution directory)
- A solution file linking all projects
- A Mac Catalyst test app verifying runtime behavior
- Console output showing ✅/❌ for each framework test

## Requirements

- [.NET 10](https://dotnet.microsoft.com/download) with iOS and Mac Catalyst workloads
- Xcode (matching your .NET workload version)
- Python 3 (for analysis scripts)

```bash
# Install workloads
dotnet workload install ios
dotnet workload install maccatalyst
```

## License

MIT
