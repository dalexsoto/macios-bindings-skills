# Binding Project Configuration Reference

Configure `.csproj` files for .NET iOS/macOS binding library projects.

## Table of Contents

- [Basic Project Structure](#basic-project-structure)
- [Target Frameworks](#target-frameworks)
- [Native References](#native-references)
- [Binding File Items](#binding-file-items)
- [Dependencies](#dependencies)
- [NuGet Packaging](#nuget-packaging)
- [Multi-Framework Projects](#multi-framework-projects)
- [Troubleshooting Build Errors](#troubleshooting-build-errors)

---

## Basic Project Structure

Minimal binding project `.csproj`:

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFrameworks>net10.0-ios</TargetFrameworks>
    <Nullable>enable</Nullable>
    <ImplicitUsings>true</ImplicitUsings>
    <IsBindingProject>true</IsBindingProject>
    <AllowUnsafeBlocks>true</AllowUnsafeBlocks>
  </PropertyGroup>

  <ItemGroup>
    <NativeReference Include="native/MyFramework.xcframework">
      <Kind>Framework</Kind>
      <SmartLink>True</SmartLink>
    </NativeReference>
  </ItemGroup>

  <ItemGroup>
    <ObjcBindingApiDefinition Include="ApiDefinition.cs" />
    <ObjcBindingCoreSource Include="StructsAndEnums.cs" />
  </ItemGroup>
</Project>
```

**Required properties:**
- `IsBindingProject` = `true` — enables the binding generator
- `AllowUnsafeBlocks` = `true` — required for native interop

---

## Target Frameworks

```xml
<!-- iOS only -->
<TargetFrameworks>net10.0-ios</TargetFrameworks>

<!-- iOS + Mac Catalyst -->
<TargetFrameworks>net10.0-ios;net10.0-maccatalyst</TargetFrameworks>

<!-- All Apple platforms -->
<TargetFrameworks>net10.0-ios;net10.0-maccatalyst;net10.0-macos;net10.0-tvos</TargetFrameworks>
```

Use `net10.0-*` (or the current .NET version). Each target framework must have a corresponding slice in the xcframework.

---

## Native References

### xcframework (Recommended)

```xml
<NativeReference Include="native/MyFramework.xcframework">
  <Kind>Framework</Kind>
  <SmartLink>True</SmartLink>
</NativeReference>
```

### Static Library

```xml
<NativeReference Include="native/libMyLibrary.a">
  <Kind>Static</Kind>
  <SmartLink>True</SmartLink>
  <ForceLoad>True</ForceLoad>
  <Frameworks>UIKit Foundation</Frameworks>
  <LinkerFlags>-lz -lsqlite3</LinkerFlags>
</NativeReference>
```

### Dynamic Library

```xml
<NativeReference Include="native/MyLibrary.dylib">
  <Kind>Dynamic</Kind>
</NativeReference>
```

### NativeReference Metadata

| Attribute | Description |
|---|---|
| `Kind` | `Framework`, `Static`, or `Dynamic` |
| `SmartLink` | `True` to strip unused code |
| `ForceLoad` | `True` to force-load all symbols (needed for categories) |
| `Frameworks` | Space-separated Apple framework dependencies |
| `WeakFrameworks` | Weakly-linked framework dependencies |
| `LinkerFlags` | Additional linker flags (e.g., `-lz -lstdc++`) |
| `IsCxx` | `True` if the library uses C++ |
| `NeedsGccExceptionHandling` | `True` for C++ exception support |

---

## Binding File Items

```xml
<ItemGroup>
  <!-- Main API definitions (interfaces with [BaseType], [Protocol], etc.) -->
  <ObjcBindingApiDefinition Include="ApiDefinition.cs" />

  <!-- Supporting types (enums, structs, delegates, constants) -->
  <ObjcBindingCoreSource Include="StructsAndEnums.cs" />

  <!-- Additional supporting files -->
  <ObjcBindingCoreSource Include="Extras.cs" />
</ItemGroup>
```

- `ObjcBindingApiDefinition` — files processed by the binding generator (interfaces → classes)
- `ObjcBindingCoreSource` — compiled directly into the assembly (enums, structs, helpers)

---

## Dependencies

### Other Binding Projects

```xml
<ItemGroup>
  <ProjectReference Include="../FBSDKCoreKit.Binding/FBSDKCoreKit.Binding.csproj" />
</ItemGroup>
```

### NuGet Dependencies

```xml
<ItemGroup>
  <PackageReference Include="Xamarin.Swift.Stdlib" Version="5.9.0" />
</ItemGroup>
```

### Framework Dependencies (System Frameworks)

Specify in the NativeReference or via linker flags:

```xml
<NativeReference Include="native/MyFramework.xcframework">
  <Kind>Framework</Kind>
  <Frameworks>UIKit Foundation CoreGraphics WebKit</Frameworks>
  <WeakFrameworks>SwiftUI</WeakFrameworks>
</NativeReference>
```

---

## NuGet Packaging

```xml
<PropertyGroup>
  <PackageId>MyCompany.MyFramework.iOS</PackageId>
  <PackageVersion>1.0.0</PackageVersion>
  <Title>MyFramework for .NET iOS</Title>
  <Authors>MyCompany</Authors>
  <Description>.NET iOS bindings for MyFramework</Description>
  <PackageLicenseExpression>MIT</PackageLicenseExpression>
  <PackageProjectUrl>https://github.com/mycompany/myframework-dotnet</PackageProjectUrl>
  <GeneratePackageOnBuild>false</GeneratePackageOnBuild>
</PropertyGroup>
```

Build the NuGet package:

```bash
dotnet pack -c Release
```

### NoBindingEmbedding

For large frameworks or when distributing xcframeworks separately:

```xml
<PropertyGroup>
  <NoBindingEmbedding>true</NoBindingEmbedding>
</PropertyGroup>
```

When `true`, the native framework is NOT embedded in the NuGet — consumers must include it separately. When `false` (default), the xcframework is embedded in the package.

---

## Multi-Framework Projects

When a vendor SDK has multiple xcframeworks with dependencies (e.g., Facebook SDK):

```
MySdk/
├── MySdk.Core.Binding/
│   ├── MySdk.Core.Binding.csproj
│   ├── ApiDefinition.cs
│   ├── StructsAndEnums.cs
│   └── native/Core.xcframework
├── MySdk.Login.Binding/
│   ├── MySdk.Login.Binding.csproj   ← References Core.Binding
│   ├── ApiDefinition.cs
│   ├── StructsAndEnums.cs
│   └── native/Login.xcframework
└── MySdk.sln
```

Dependent project references:

```xml
<!-- In MySdk.Login.Binding.csproj -->
<ItemGroup>
  <ProjectReference Include="../MySdk.Core.Binding/MySdk.Core.Binding.csproj" />
</ItemGroup>
```

---

## Troubleshooting Build Errors

### Common Binding Generator Errors

| Error | Cause | Fix |
|---|---|---|
| `BI1001` | Missing `[BaseType]` | Add `[BaseType (typeof (NSObject))]` |
| `BI1002` | Duplicate selector | Check for duplicate `[Export]` values |
| `BI1046` | Missing type | Ensure referenced types are bound or imported |
| `BI1117` | Static member in category | Use `[Category (allowStaticMembers: true)]` or move to main class |
| `CS0246` | Type not found | Add missing `using` directive or bind the type |
| `CS0311` | Generic type constraint | Use untyped `NSSet`/`NSDictionary` for custom bound types (they don't implement `INativeObject`) |
| `CS0535` | Missing interface member | Implement all `[Abstract]` members |
| `CS0108`/`CS0114` | Hides inherited member | Add `[New]` attribute to the binding definition |
| `CS1503` | Method group conversion | Rename method to avoid conflict with NSObject inherited members (e.g., `Handle` → `HandleUrl`) |

### Linker Errors

| Error | Fix |
|---|---|
| `Undefined symbol _OBJC_CLASS_$_...` | Add xcframework `NativeReference` to the **app** project (not just binding project) |
| `Undefined symbol _ConstantName` | Change `[Field]` library from `"__Internal"` to the framework name (e.g., `"FBSDKCoreKit"`) |
| `duplicate symbol` | Check for conflicts between binding projects |
| `ld: framework not found` | Add framework to `Frameworks` metadata |
| Swift stdlib errors | Add `Xamarin.Swift.Stdlib` NuGet package |

### Runtime Errors

| Error | Fix |
|---|---|
| `Selector not found` | Verify selector string matches header exactly |
| `unrecognized selector sent to class` | Swift factory class method doesn't exist at runtime — use `initWith*` constructor instead |
| `Use of unimplemented initializer 'init()'` | Add `[DisableDefaultCtor]` to the binding interface |
| `NSInvalidArgumentException` | Check parameter types and nullability |
| `ClassNotFoundException` | Verify `[BaseType (Name = "...")]` matches ObjC class |

### Native References in Multi-Project Solutions

When using `NoBindingEmbedding=true` or project references, native xcframeworks from binding projects may **not** automatically flow to the consuming app at link time. Add `<NativeReference>` entries directly to the app `.csproj`:

```xml
<!-- In the app project .csproj -->
<ItemGroup>
  <NativeReference Include="path/to/MyFramework.xcframework">
    <Kind>Framework</Kind>
    <SmartLink>True</SmartLink>
  </NativeReference>
</ItemGroup>
```
