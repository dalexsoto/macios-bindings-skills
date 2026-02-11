# Objective-C Header Translation Guide

Translate Objective-C headers to C# binding definitions for dotnet/macios binding projects.

## Table of Contents

- [Class Translation](#class-translation)
- [Property Translation](#property-translation)
- [Method Translation](#method-translation)
- [Protocol Translation](#protocol-translation)
- [Enum Translation](#enum-translation)
- [Constant and Notification Translation](#constant-and-notification-translation)
- [Block Translation](#block-translation)
- [Category Translation](#category-translation)
- [Swift-Generated Headers](#swift-generated-headers)

---

## Class Translation

### Objective-C

```objc
NS_SWIFT_NAME(MyManager)
@interface FBMyManager : NSObject

@property (class, nonatomic, readonly) FBMyManager *sharedInstance;
- (instancetype)init NS_UNAVAILABLE;
+ (instancetype)new NS_UNAVAILABLE;

@end
```

### C#

```csharp
[DisableDefaultCtor]
[BaseType (typeof (NSObject), Name = "FBMyManager")]
interface MyManager {
    [Static]
    [Export ("sharedInstance")]
    MyManager SharedInstance { get; }
}
```

**Key rules:**
- `NS_SWIFT_NAME(X)` → Use `X` as the C# class name, put ObjC name in `Name =`
- `NS_UNAVAILABLE` on `init` → `[DisableDefaultCtor]`
- Class inheriting `NSObject` → `[BaseType (typeof (NSObject))]`
- Class inheriting other bound class → `[BaseType (typeof (ParentClass))]`
- `NS_ASSUME_NONNULL_BEGIN` scope → Properties/params are non-null by default

---

## Property Translation

### Objective-C

```objc
@property (nonatomic, copy) NSString *name;
@property (nonatomic, readonly) NSUInteger count;
@property (nonatomic, weak, nullable) id<FBDelegate> delegate;
@property (nonatomic, strong) NSArray<NSString *> *items;
@property (class, nonatomic, copy, nullable) FBToken *currentToken;
@property (nonatomic, readonly, getter=isActive) BOOL active;
```

### C#

```csharp
[Export ("name")]
string Name { get; set; }

[Export ("count")]
nuint Count { get; }

[NullAllowed]
[Export ("delegate", ArgumentSemantic.Weak)]
NSObject WeakDelegate { get; set; }

[Wrap ("WeakDelegate")]
[NullAllowed]
IFBDelegate Delegate { get; set; }

[Export ("items", ArgumentSemantic.Copy)]
string[] Items { get; set; }

[Static]
[NullAllowed]
[Export ("currentToken", ArgumentSemantic.Copy)]
FBToken CurrentToken { get; set; }

[Export ("active")]
bool Active { [Bind ("isActive")] get; }
```

**Property attribute mapping:**
| ObjC | C# |
|---|---|
| `copy` | `ArgumentSemantic.Copy` |
| `strong`/`retain` | `ArgumentSemantic.Strong` (or omit for objects) |
| `weak` | `ArgumentSemantic.Weak` |
| `assign` | `ArgumentSemantic.Assign` (default for value types) |
| `readonly` | Only `get;` accessor |
| `nullable` | `[NullAllowed]` |
| `class` | `[Static]` |
| `getter=customName` | `[Bind ("customName")] get;` |

---

## Method Translation

### Objective-C

```objc
- (void)configureWithAppID:(NSString *)appID;
- (BOOL)application:(UIApplication *)app openURL:(NSURL *)url options:(NSDictionary<UIApplicationOpenURLOptionsKey, id> *)options;
- (nullable NSData *)fetchDataAndReturnError:(NSError **)error;
+ (instancetype)managerWithConfiguration:(FBConfig *)config;
- (void)loadDataWithCompletion:(void (^)(NSData * _Nullable data, NSError * _Nullable error))completion;
```

### C#

```csharp
[Export ("configureWithAppID:")]
void Configure (string appId);

[Export ("application:openURL:options:")]
bool OpenUrl (UIApplication app, NSUrl url, NSDictionary<NSString, NSObject> options);

[Export ("fetchDataAndReturnError:")]
[return: NullAllowed]
NSData FetchData ([NullAllowed] out NSError error);

[Static]
[Export ("managerWithConfiguration:")]
MyManager Create (FBConfig config);

[Async]
[Export ("loadDataWithCompletion:")]
void LoadData (Action<NSData, NSError> completion);
```

**Method rules:**
- Selector is the full ObjC method name with colons: `application:openURL:options:`
- Factory methods (`+method`) → `[Static]`, name as `Create`/`From`/`Get`
- `NSError **` param → `[NullAllowed] out NSError error`
- Completion blocks → delegate type or `Action<>`, add `[Async]` for async support
- C# method name follows .NET conventions (PascalCase, meaningful name)

---

## Protocol Translation

### Objective-C

```objc
@protocol FBLoginDelegate <NSObject>
@required
- (void)loginManager:(FBLoginManager *)manager didCompleteWithResult:(FBLoginResult *)result error:(NSError *)error;
@optional
- (void)loginManagerDidCancel:(FBLoginManager *)manager;
@end
```

### C#

```csharp
[Protocol, Model]
[BaseType (typeof (NSObject))]
interface FBLoginDelegate {
    [Abstract]
    [Export ("loginManager:didCompleteWithResult:error:")]
    [EventArgs ("FBLoginCompleted")]
    void DidComplete (FBLoginManager manager, FBLoginResult result, [NullAllowed] NSError error);

    [Export ("loginManagerDidCancel:")]
    [EventArgs ("FBLoginCancelled")]
    void DidCancel (FBLoginManager manager);
}

// Always declare the empty interface
interface IFBLoginDelegate {}
```

**Protocol rules:**
- `@required` → `[Abstract]`
- `@optional` → no `[Abstract]` (default)
- Always add empty `interface IProtocolName {}` declaration
- Use `[EventArgs ("Name")]` when generating events
- First parameter (sender) is excluded from EventArgs

---

## Enum Translation

### Objective-C (NS_ENUM)

```objc
typedef NS_ENUM(NSInteger, FBLoginStatus) {
    FBLoginStatusUnknown = 0,
    FBLoginStatusLoggedIn,
    FBLoginStatusLoggedOut,
};
```

### C#

```csharp
[Native]
public enum FBLoginStatus : long {
    Unknown = 0,
    LoggedIn,
    LoggedOut,
}
```

### Objective-C (NS_OPTIONS)

```objc
typedef NS_OPTIONS(NSUInteger, FBPermissions) {
    FBPermissionsNone = 0,
    FBPermissionsEmail = 1 << 0,
    FBPermissionsProfile = 1 << 1,
    FBPermissionsFriends = 1 << 2,
};
```

### C#

```csharp
[Native]
[Flags]
public enum FBPermissions : ulong {
    None = 0,
    Email = 1 << 0,
    Profile = 1 << 1,
    Friends = 1 << 2,
}
```

**Enum rules:**
- `NS_ENUM(NSInteger, ...)` → `[Native] enum Name : long`
- `NS_ENUM(NSUInteger, ...)` → `[Native] enum Name : ulong`
- `NS_OPTIONS` → add `[Flags]`
- Strip common prefix from member names (`FBLoginStatus` prefix → just `Unknown`, etc.)
- Place in `StructsAndEnums.cs`

---

## Constant and Notification Translation

### Objective-C

```objc
FOUNDATION_EXPORT NSNotificationName const FBSDKAccessTokenDidChangeNotification;
FOUNDATION_EXPORT NSString *const FBSDKAccessTokenChangeOldKey;
FOUNDATION_EXPORT NSErrorDomain const FBSDKErrorDomain;
```

### C#

```csharp
// In a [Static] interface or [partial] class
[Static]
interface Constants {
    [Notification]
    [Field ("FBSDKAccessTokenDidChangeNotification")]
    NSString AccessTokenDidChangeNotification { get; }

    [Field ("FBSDKAccessTokenChangeOldKey")]
    NSString AccessTokenChangeOldKey { get; }

    [Field ("FBSDKErrorDomain")]
    NSString ErrorDomain { get; }
}
```

---

## Block Translation

### Common Patterns

| Objective-C Block | C# |
|---|---|
| `void (^)(void)` | `Action` |
| `void (^)(BOOL)` | `Action<bool>` |
| `void (^)(NSString *)` | `Action<NSString>` |
| `void (^)(id _Nullable, NSError * _Nullable)` | Custom delegate |
| `BOOL (^)(id)` | Custom delegate returning `bool` |

### Complex Block

```objc
typedef void (^FBGraphRequestCompletion)(id _Nullable connection,
                                          id _Nullable result,
                                          NSError * _Nullable error);
```

```csharp
delegate void FBGraphRequestCompletion (
    [NullAllowed] NSObject connection,
    [NullAllowed] NSObject result,
    [NullAllowed] NSError error);
```

---

## Category Translation

### Objective-C

```objc
@interface UIButton (FBSDKButton)
- (void)fb_configureWithTitle:(NSString *)title;
@end
```

### C#

```csharp
[Category]
[BaseType (typeof (UIButton))]
interface UIButton_FBSDKButton {
    [Export ("fb_configureWithTitle:")]
    void ConfigureWithTitle (string title);
}
```

---

## Swift-Generated Headers

Frameworks written in Swift expose an auto-generated `-Swift.h` header. Key differences:

- Classes inherit from `NSObject` via `SWIFT_CLASS`
- Methods use `SWIFT_METHOD` macros
- Enum values may use different naming
- Some types may be opaque (`SWIFT_CLASS_NAMED`)

When binding Swift frameworks:
1. Use the generated ObjC header (`*-Swift.h`, not the Swift interface)
2. Map `SWIFT_CLASS("ClassName")` to `[BaseType (Name = "ClassName")]`
3. Check for `NS_SWIFT_NAME` annotations for proper naming
4. Swift-only types without `@objc` cannot be bound

### Swift-Specific Pitfalls

**Factory class methods may not exist at runtime:**
Swift convenience initializers appear in the `-Swift.h` header as class methods (e.g., `+ (FBSDKSharePhoto *)photoWithImage:(UIImage *)image isUserGenerated:(BOOL)isUserGenerated`) but may not be registered in the ObjC runtime. Always **prefer binding `initWith*` methods** over `+className` factory methods for Swift classes. If you must bind a factory method, test it at runtime.

**Default initializers may be unavailable:**
Many Swift classes mark `init()` as `NS_UNAVAILABLE` or simply don't implement it. If the header shows `- (nonnull instancetype)init SWIFT_UNAVAILABLE;` or if there's no `init` method, add `[DisableDefaultCtor]` to the binding. Calling an unavailable init crashes at runtime: `Fatal error: Use of unimplemented initializer 'init()'`.

**SWIFT_CLASS vs SWIFT_CLASS_NAMED:**
```objc
// Simple — ObjC name matches Swift name
SWIFT_CLASS("FBSDKAccessToken")
@interface FBSDKAccessToken : NSObject

// Named — ObjC name differs from Swift name
SWIFT_CLASS_NAMED("LoginManager")
@interface FBSDKLoginManager : NSObject
```

Both should use `[BaseType]` with the actual ObjC class name:
```csharp
[BaseType (typeof (NSObject), Name = "FBSDKLoginManager")]
interface LoginManager { }
```

**NS_REFINED_FOR_SWIFT:**
Methods marked with `NS_REFINED_FOR_SWIFT` have a different interface in Swift (usually prefixed with `__`). Bind the ObjC version as-is.

**Bridged types:**
Swift `String` becomes `NSString`, `Array` becomes `NSArray`, `Dictionary` becomes `NSDictionary`, `Set` becomes `NSSet` in ObjC. Use the Foundation types in your bindings.
