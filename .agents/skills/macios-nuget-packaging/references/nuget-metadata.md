# NuGet Metadata Reference for Binding Packages

Complete reference for NuGet metadata properties commonly used in .NET binding projects.

## Required Properties

| Property | Description | Example |
|---|---|---|
| `PackageId` | Unique package identifier on NuGet.org | `MyCompany.Framework.iOS` |
| `PackageVersion` | SemVer version | `18.0.2` |
| `Description` | Package description shown on NuGet.org | `C# bindings for Framework` |
| `Authors` | Package authors (comma-separated) | `Your Name, Your Company` |

## Recommended Properties

| Property | Description | Example |
|---|---|---|
| `Title` | Display title (can differ from PackageId) | `Framework .NET Bindings` |
| `Copyright` | Copyright notice | `Copyright © 2025 Company` |
| `PackageLicenseExpression` | SPDX license ID | `MIT`, `Apache-2.0` |
| `PackageProjectUrl` | Project homepage URL | `https://github.com/...` |
| `RepositoryUrl` | Source code URL | `https://github.com/...` |
| `RepositoryType` | VCS type | `git` |
| `PackageTags` | Semicolon-separated tags | `ios;maccatalyst;bindings` |
| `PackageReadmeFile` | README to show on NuGet.org | `README.md` |
| `PackageIcon` | Package icon (PNG, 128x128) | `icon.png` |

## Build & Pack Properties

| Property | Description | Default |
|---|---|---|
| `IsBindingProject` | Marks this as a binding project | Must be `true` |
| `NoBindingEmbedding` | If true, don't embed native framework in NuGet | `false` |
| `GenerateDocumentationFile` | Generate XML docs | `false` |
| `IncludeSymbols` | Generate .snupkg symbol package | `false` |
| `SymbolPackageFormat` | Symbol package format | `snupkg` |

## Binding-Specific ItemGroups

```xml
<!-- API definition file (required) -->
<ObjcBindingApiDefinition Include="ApiDefinition.cs" />

<!-- Additional C# source (enums, structs) -->
<ObjcBindingCoreSource Include="StructsAndEnums.cs" />

<!-- Native framework reference -->
<NativeReference Include="../Frameworks/MyFramework.xcframework">
  <Kind>Framework</Kind>
  <SmartLink>True</SmartLink>
  <Frameworks>Foundation UIKit CoreGraphics</Frameworks>
  <LinkerFlags></LinkerFlags>
</NativeReference>
```

## NativeReference Metadata

| Metadata | Description | Values |
|---|---|---|
| `Kind` | Type of native reference | `Framework`, `Static`, `Dynamic` |
| `SmartLink` | Strip unused architectures | `True` / `False` |
| `Frameworks` | System frameworks to link | Space-separated: `Foundation UIKit` |
| `WeakFrameworks` | Optional system frameworks | Space-separated |
| `LinkerFlags` | Additional linker flags | e.g., `-lz -lsqlite3` |
| `IsCxx` | Link C++ standard library | `True` / `False` |
| `ForceLoad` | Force-load the library | `True` / `False` |

## Package Naming Conventions

For iOS/Mac Catalyst bindings:

```
{Company}.{Framework}.iOS              — Single framework
{Company}.{SDK}.{Component}.iOS        — SDK component
{Company}.{SDK}.iOS                    — Meta-package (all components)
```

Examples:
```
Xamarin.Facebook.Core.iOS
Xamarin.Facebook.Login.iOS
Xamarin.Facebook.iOS                   — meta-package
Microsoft.Maps.iOS
Google.Analytics.iOS
```

## Version Alignment

Best practices for version numbers:

| Scenario | Approach | Example |
|---|---|---|
| 1:1 with native SDK | Match native version | Native 18.0.2 → NuGet 18.0.2 |
| Binding-only fix | Add 4th segment | NuGet 18.0.2.1 |
| Pre-release | SemVer pre-release tag | NuGet 18.0.2-preview.1 |
| Breaking binding change | Major version bump | NuGet 19.0.0 (even if native is 18.x) |

## Package Dependencies

When your binding depends on another binding NuGet:

```xml
<ItemGroup>
  <!-- During development: project reference -->
  <ProjectReference Include="../Core.Binding/Core.Binding.csproj" />

  <!-- When published, dotnet pack converts this to:
       <dependency id="MyCompany.Core.iOS" version="1.0.0" /> -->
</ItemGroup>
```

For published packages where the dependency is already on NuGet:

```xml
<ItemGroup>
  <PackageReference Include="MyCompany.Core.iOS" Version="1.0.0" />
</ItemGroup>
```

## License File vs Expression

```xml
<!-- SPDX expression (simpler, for standard licenses) -->
<PackageLicenseExpression>MIT</PackageLicenseExpression>

<!-- License file (for custom or combined licenses) -->
<PackageLicenseFile>LICENSE</PackageLicenseFile>
<!-- Must also pack the file -->
<None Include="LICENSE" Pack="true" PackagePath="" />

<!-- Note: You cannot use both expression and file -->
```

## Including Additional Files

```xml
<ItemGroup>
  <!-- README shown on NuGet.org -->
  <None Include="README.md" Pack="true" PackagePath="" />

  <!-- Package icon -->
  <None Include="icon.png" Pack="true" PackagePath="" />

  <!-- License file -->
  <None Include="LICENSE" Pack="true" PackagePath="" />

  <!-- Third-party notice -->
  <None Include="THIRD-PARTY-NOTICES" Pack="true" PackagePath="" />
</ItemGroup>
```
