# Objective-C Declaration Patterns → C# Bindings

Quick-reference for translating ObjC header declarations to C# binding code.

## Class Declarations

```objc
// Basic class
@interface MyClass : NSObject
@end
```
```csharp
[BaseType (typeof (NSObject))]
interface MyClass { }
```

```objc
// Swift-named class
SWIFT_CLASS_NAMED("MyClass")
@interface PREFIXMyClass : NSObject
@end
```
```csharp
[BaseType (typeof (NSObject), Name = "PREFIXMyClass")]
interface MyClass { }
```

```objc
// Class with protocol conformance
@interface MyClass : NSObject <NSCopying, NSSecureCoding>
@end
```
```csharp
[BaseType (typeof (NSObject))]
interface MyClass : INSCopying, INSSecureCoding { }
```

```objc
// Class with delegate
@interface MyClass : NSObject
@property (nonatomic, weak, nullable) id<MyDelegate> delegate;
@end
```
```csharp
[BaseType (typeof (NSObject),
           Delegates = new[] { "WeakDelegate" },
           Events = new[] { typeof (MyDelegate) })]
interface MyClass {
    [Export ("delegate", ArgumentSemantic.Weak)]
    [NullAllowed]
    NSObject WeakDelegate { get; set; }

    [Wrap ("WeakDelegate")]
    [NullAllowed]
    IMyDelegate Delegate { get; set; }
}
```

## Protocol Declarations

```objc
// Delegate protocol (has required + optional)
@protocol MyDelegate <NSObject>
@required
- (void)myClass:(MyClass *)sender didFinishWithResult:(MyResult *)result;
@optional
- (void)myClassDidCancel:(MyClass *)sender;
@end
```
```csharp
[Protocol, Model]
[BaseType (typeof (NSObject))]
interface MyDelegate {
    [Abstract]
    [Export ("myClass:didFinishWithResult:")]
    void DidFinish (MyClass sender, MyResult result);

    [Export ("myClassDidCancel:")]
    void DidCancel (MyClass sender);
}

interface IMyDelegate { }
```

```objc
// Type-constraint protocol (no @optional, used as param type)
@protocol MyConfigurable <NSObject>
- (void)configureWithOptions:(NSDictionary *)options;
@end
```
```csharp
[Protocol]
[BaseType (typeof (NSObject))]
interface MyConfigurable {
    [Abstract]
    [Export ("configureWithOptions:")]
    void Configure (NSDictionary options);
}

interface IMyConfigurable { }
```

## Property Patterns

```objc
@property (nonatomic, readonly, copy) NSString *name;
```
```csharp
[Export ("name")]
string Name { get; }
```

```objc
@property (nonatomic, strong) UIImage *icon;
```
```csharp
[Export ("icon", ArgumentSemantic.Strong)]
UIImage Icon { get; set; }
```

```objc
@property (nonatomic, copy, nullable) NSURL *url;
```
```csharp
[NullAllowed]
[Export ("url", ArgumentSemantic.Copy)]
NSUrl Url { get; set; }
```

```objc
@property (class, nonatomic, readonly) MyClass *sharedInstance;
```
```csharp
[Static]
[Export ("sharedInstance")]
MyClass SharedInstance { get; }
```

```objc
@property (nonatomic, readonly) NSArray<NSString *> *permissions;
```
```csharp
[Export ("permissions")]
string[] Permissions { get; }
```

```objc
@property (nonatomic, readonly) NSDictionary<NSString *, id> *parameters;
```
```csharp
[Export ("parameters")]
NSDictionary<NSString, NSObject> Parameters { get; }
```

```objc
// NSDictionary/NSSet with custom types — use untyped!
@property (nonatomic, readonly) NSSet<FBPermission *> *requestedPermissions;
```
```csharp
// Custom types don't implement INativeObject — use untyped
[Export ("requestedPermissions")]
NSSet RequestedPermissions { get; }
```

## Method Patterns

```objc
// No params
- (void)reset;
```
```csharp
[Export ("reset")]
void Reset ();
```

```objc
// One param
- (void)logEvent:(NSString *)eventName;
```
```csharp
[Export ("logEvent:")]
void LogEvent (string eventName);
```

```objc
// Multiple params
- (void)logEvent:(NSString *)eventName
      parameters:(NSDictionary<NSString *, id> *)parameters;
```
```csharp
[Export ("logEvent:parameters:")]
void LogEvent (string eventName, [NullAllowed] NSDictionary parameters);
```

```objc
// Return value
- (BOOL)isValid;
```
```csharp
[Export ("isValid")]
bool IsValid { get; }  // or bool IsValid (); — prefer property for no-arg getters
```

```objc
// Static method
+ (void)initialize;
```
```csharp
[Static]
[Export ("initialize")]
void Initialize ();
```

```objc
// Constructor
- (instancetype)initWithFrame:(CGRect)frame;
```
```csharp
[Export ("initWithFrame:")]
NativeHandle Constructor (CGRect frame);
```

```objc
// Failable constructor
- (nullable instancetype)initWithString:(NSString *)string;
```
```csharp
[Export ("initWithString:")]
NativeHandle Constructor (string value);
```

```objc
// Completion handler
- (void)fetchDataWithCompletion:(void (^)(NSData * _Nullable data, NSError * _Nullable error))completion;
```
```csharp
[Export ("fetchDataWithCompletion:")]
[Async]
void FetchData (Action<NSData, NSError> completion);
```

## Enum Patterns

```objc
typedef NS_ENUM(NSInteger, MyStatus) {
    MyStatusUnknown = 0,
    MyStatusActive = 1,
    MyStatusInactive = 2,
};
```
```csharp
[Native]
public enum MyStatus : long {
    Unknown = 0,
    Active = 1,
    Inactive = 2,
}
```

```objc
typedef NS_OPTIONS(NSUInteger, MyOptions) {
    MyOptionsNone    = 0,
    MyOptionsOptionA = 1 << 0,
    MyOptionsOptionB = 1 << 1,
    MyOptionsOptionC = 1 << 2,
    MyOptionsAll     = 0x7,
};
```
```csharp
[Native]
[Flags]
public enum MyOptions : ulong {
    None = 0,
    OptionA = 1 << 0,
    OptionB = 1 << 1,
    OptionC = 1 << 2,
    All = 0x7,
}
```

```objc
// String-backed enum (Swift)
typedef NSString * MyStringEnum NS_TYPED_ENUM;
```
```csharp
[StrongDictionary ("MyStringEnumKeys")]
// or use [BindAs] with NSString constants
enum MyStringEnum {
    [Field ("MyStringEnumValue1", "FrameworkName")]
    Value1,
    [Field ("MyStringEnumValue2", "FrameworkName")]
    Value2,
}
```

## Constant Patterns

```objc
FOUNDATION_EXPORT NSString *const MyErrorDomain;
```
```csharp
[Field ("MyErrorDomain", "FrameworkName")]
NSString ErrorDomain { get; }
```

```objc
FOUNDATION_EXPORT NSNotificationName const MyDidChangeNotification;
```
```csharp
[Notification]
[Field ("MyDidChangeNotification", "FrameworkName")]
NSString DidChangeNotification { get; }
```

```objc
FOUNDATION_EXPORT const double MyVersionNumber;
```
```csharp
[Field ("MyVersionNumber", "FrameworkName")]
double VersionNumber { get; }
```

## Block / Delegate Type Patterns

```objc
typedef void (^MyCompletionBlock)(BOOL success, NSError * _Nullable error);
```
```csharp
delegate void MyCompletionHandler (bool success, [NullAllowed] NSError error);
```

```objc
typedef NSString * _Nullable (^MyTransformBlock)(NSString *input);
```
```csharp
delegate string MyTransformHandler (string input);
```

## Nullability Annotations

| ObjC Annotation | C# Binding |
|---|---|
| `_Nonnull` / `nonnull` | No attribute (default) |
| `_Nullable` / `nullable` | `[NullAllowed]` |
| `_Null_unspecified` | `[NullAllowed]` (safer) |
| `NS_ASSUME_NONNULL_BEGIN/END` | Everything inside is nonnull unless annotated |

## Unavailability Markers

```objc
- (instancetype)init NS_UNAVAILABLE;
```
```csharp
[DisableDefaultCtor]  // on the interface
```

```objc
+ (instancetype)new NS_UNAVAILABLE;
```
```csharp
[DisableDefaultCtor]  // same effect
```

```objc
- (void)oldMethod __deprecated_msg("Use newMethod instead");
```
```csharp
[Deprecated (PlatformName.iOS, 16, 0, message: "Use 'NewMethod' instead.")]
[Export ("oldMethod")]
void OldMethod ();
```

## NSObject Member Conflicts

These names conflict with `NSObject` base class members. Handle carefully:

| Member Name | Conflict | Solution |
|---|---|---|
| `Handle` | `NSObject.Handle` property | Rename to `HandleUrl`, `HandleEvent`, etc. |
| `Description` | `NSObject.Description` | Add `[New]` attribute |
| `Hash` | `NSObject.GetHashCode()` | Add `[New]` attribute |
| `IsEqual` | `NSObject.IsEqual()` | Add `[New]` attribute |
| `Class` | `NSObject.Class` | Rename to `ClassType` or add `[New]` |
| `Copy` | `NSObject.Copy()` | Add `[New]` if semantics differ |
| `RetainCount` | `NSObject.RetainCount` | Don't bind (internal) |
