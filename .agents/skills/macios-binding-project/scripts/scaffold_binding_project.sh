#!/bin/bash
# Scaffold a .NET binding project for a native xcframework.
#
# Usage: scaffold_binding_project.sh <FrameworkName> <path-to-xcframework> [output-dir]
#
# Creates a complete .NET iOS binding library project structure.

set -euo pipefail

FRAMEWORK_NAME="${1:?Usage: scaffold_binding_project.sh <FrameworkName> <path-to-xcframework> [output-dir]}"
XCFRAMEWORK_PATH="${2:?Usage: scaffold_binding_project.sh <FrameworkName> <path-to-xcframework> [output-dir]}"
OUTPUT_DIR="${3:-.}"

PROJECT_DIR="${OUTPUT_DIR}/${FRAMEWORK_NAME}.Binding"

if [ -d "$PROJECT_DIR" ]; then
    echo "Error: ${PROJECT_DIR} already exists" >&2
    exit 1
fi

if [ ! -d "$XCFRAMEWORK_PATH" ]; then
    echo "Error: ${XCFRAMEWORK_PATH} does not exist" >&2
    exit 1
fi

echo "Creating binding project: ${FRAMEWORK_NAME}.Binding"

mkdir -p "${PROJECT_DIR}"

# Create .csproj
cat > "${PROJECT_DIR}/${FRAMEWORK_NAME}.Binding.csproj" << CSPROJ
<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <TargetFrameworks>net10.0-ios</TargetFrameworks>
    <!-- Uncomment additional platforms as needed:
    <TargetFrameworks>net10.0-ios;net10.0-maccatalyst</TargetFrameworks>
    -->
    <Nullable>enable</Nullable>
    <ImplicitUsings>true</ImplicitUsings>
    <IsBindingProject>true</IsBindingProject>
    <NoBindingEmbedding>true</NoBindingEmbedding>
    <AllowUnsafeBlocks>true</AllowUnsafeBlocks>
    <RootNamespace>${FRAMEWORK_NAME}</RootNamespace>
  </PropertyGroup>

  <!-- NuGet Package Metadata -->
  <PropertyGroup>
    <PackageId>${FRAMEWORK_NAME}.iOS</PackageId>
    <PackageVersion>1.0.0</PackageVersion>
    <Title>${FRAMEWORK_NAME} for .NET iOS</Title>
    <Description>.NET iOS binding for ${FRAMEWORK_NAME}</Description>
  </PropertyGroup>

  <!-- Native Reference -->
  <ItemGroup>
    <NativeReference Include="native/${FRAMEWORK_NAME}.xcframework">
      <Kind>Framework</Kind>
      <SmartLink>True</SmartLink>
    </NativeReference>
  </ItemGroup>

  <!-- Binding Files -->
  <ItemGroup>
    <ObjcBindingApiDefinition Include="ApiDefinition.cs" />
    <ObjcBindingCoreSource Include="StructsAndEnums.cs" />
  </ItemGroup>

</Project>
CSPROJ

# Create ApiDefinition.cs stub
cat > "${PROJECT_DIR}/ApiDefinition.cs" << 'APICS'
using System;
using Foundation;
using ObjCRuntime;
using UIKit;

APICS

echo "namespace ${FRAMEWORK_NAME} {" >> "${PROJECT_DIR}/ApiDefinition.cs"
cat >> "${PROJECT_DIR}/ApiDefinition.cs" << 'APICS'

    // TODO: Add binding interfaces here.
    // For each Objective-C @interface, create:
    //
    // [BaseType (typeof (NSObject))]
    // interface ClassName {
    //     [Export ("propertyName")]
    //     string PropertyName { get; set; }
    //
    //     [Export ("methodName:")]
    //     void MethodName (string parameter);
    // }
    //
    // For each @protocol, create:
    //
    // [Protocol, Model]
    // [BaseType (typeof (NSObject))]
    // interface DelegateName {
    //     [Abstract]
    //     [Export ("requiredMethod:")]
    //     void RequiredMethod (NSObject sender);
    // }
    //
    // interface IDelegateName {}
}
APICS

# Create StructsAndEnums.cs stub
cat > "${PROJECT_DIR}/StructsAndEnums.cs" << ENUMCS
using System;
using ObjCRuntime;

namespace ${FRAMEWORK_NAME} {

    // TODO: Add enums here.
    // For NS_ENUM / NS_OPTIONS:
    //
    // [Native]
    // public enum MyStatus : long {
    //     Unknown = 0,
    //     Ready = 1,
    //     Error = 2,
    // }
    //
    // [Native]
    // [Flags]
    // public enum MyOptions : ulong {
    //     None = 0,
    //     OptionA = 1 << 0,
    //     OptionB = 1 << 1,
    // }
}
ENUMCS

# Copy or link xcframework
mkdir -p "${PROJECT_DIR}/native"
XCFW_RESOLVED=$(cd "$XCFRAMEWORK_PATH" && pwd)
ln -s "$XCFW_RESOLVED" "${PROJECT_DIR}/native/${FRAMEWORK_NAME}.xcframework" 2>/dev/null || \
    cp -R "$XCFRAMEWORK_PATH" "${PROJECT_DIR}/native/${FRAMEWORK_NAME}.xcframework"

echo ""
echo "✅ Created ${PROJECT_DIR}/"
echo "   ├── ${FRAMEWORK_NAME}.Binding.csproj"
echo "   ├── ApiDefinition.cs"
echo "   ├── StructsAndEnums.cs"
echo "   └── native/${FRAMEWORK_NAME}.xcframework"
echo ""
echo "Next steps:"
echo "  1. Analyze headers: python3 scripts/analyze_xcframework.py ${XCFRAMEWORK_PATH}"
echo "  2. Fill in ApiDefinition.cs with binding interfaces"
echo "  3. Fill in StructsAndEnums.cs with enum definitions"
echo "  4. Build: dotnet build ${PROJECT_DIR}/${FRAMEWORK_NAME}.Binding.csproj"
