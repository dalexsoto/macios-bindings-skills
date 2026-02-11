# Test Patterns for Binding Verification

Detailed patterns for exercising different binding types at runtime.

## Enums (StructsAndEnums.cs)

```csharp
// Native enum
var status = MyStatus.Active;
Console.WriteLine ($"Enum value: {(long)status}");

// [Native] backed enum (nint/nuint)
var code = MyErrorCode.NotFound;
Console.WriteLine ($"Native enum: {code} = {(long)code}");

// String-backed enum ([BindAs])
var type = MyType.Document;
Console.WriteLine ($"String enum: {type}");
```

## Field Constants

```csharp
// NSString constants
var domain = MyConstants.ErrorDomain;
Console.WriteLine ($"Error domain: {domain}");

// Notification names
var name = MyConstants.DidChangeNotification;
Console.WriteLine ($"Notification: {name}");

// Numeric constants
var version = MyConstants.VersionNumber;
Console.WriteLine ($"Version: {version}");
```

**If field constants crash with "Undefined symbol"**, the `[Field]` library name is wrong. Must be the framework name, not `"__Internal"`.

## Static Properties and Methods

```csharp
// Singleton / shared instance
var shared = MyManager.SharedInstance;
Console.WriteLine ($"Shared: {shared != null}");

// SDK version
var version = MySDK.Version;
Console.WriteLine ($"Version: {version}");

// Class-level configuration
MySDK.Configure (new NSDictionary ());
Console.WriteLine ("Configured");
```

## Constructors

```csharp
// Default constructor (only if NOT [DisableDefaultCtor])
var obj = new MyClass ();

// Parameterized constructor
var obj = new MyClass ("parameter");

// Constructor with multiple parameters
var obj = new MyClass ("name", 42, true);

// Constructor from native handle (internal, used by runtime)
// Don't test this directly — it's called by the binding infrastructure
```

**Swift classes often crash with default constructor.** Always test with parameterized constructors first.

## Instance Properties

```csharp
var obj = new MyClass ("test");

// Read-only property
var name = obj.Name;
Console.WriteLine ($"Name: {name}");

// Read-write property
obj.IsEnabled = true;
Console.WriteLine ($"Enabled: {obj.IsEnabled}");

// Nullable property
obj.OptionalValue = null;
var val = obj.OptionalValue;
Console.WriteLine ($"Optional: {val?.ToString () ?? "null"}");
```

## Instance Methods

```csharp
var obj = new MyClass ("test");

// Simple method
obj.Reset ();

// Method with return value
var result = obj.Calculate (42);
Console.WriteLine ($"Result: {result}");

// Method with out parameter
obj.TryParse ("input", out var parsed);

// Method with completion handler (if not async)
obj.LoadData ((data, error) => {
    Console.WriteLine ($"Data: {data?.Length ?? 0} bytes");
});
```

## Protocols / Delegates

```csharp
// Create a delegate implementation
class MyDelegateImpl : MyDelegate {
    public override void DidFinish (MyClass sender)
    {
        Console.WriteLine ("Delegate called!");
    }
}

// Set the delegate
var obj = new MyClass ();
var del = new MyDelegateImpl ();
obj.Delegate = del;

// Trigger the delegate (framework-specific)
obj.Start ();
```

## Blocks / Callbacks

```csharp
// Action block (no return)
obj.SetCallback (() => {
    Console.WriteLine ("Callback fired");
});

// Function block (with return)
obj.SetValidator ((input) => {
    return input.Length > 0;
});

// Completion handler
obj.FetchData ((result, error) => {
    if (error != null)
        Console.WriteLine ($"Error: {error.LocalizedDescription}");
    else
        Console.WriteLine ($"Got {result.Length} items");
});
```

## Async Methods

```csharp
// [Async] attributed methods generate *Async variants
var data = await obj.LoadDataAsync ();
Console.WriteLine ($"Loaded {data.Length} bytes");

// Error handling
try {
    await obj.ProcessAsync ();
} catch (NSErrorException ex) {
    Console.WriteLine ($"Error: {ex.Error.LocalizedDescription}");
}
```

## Notifications

```csharp
// Observe a notification
var observer = NSNotificationCenter.DefaultCenter.AddObserver (
    MyClass.DidChangeNotification,
    (notification) => {
        Console.WriteLine ($"Changed: {notification.Object}");
    });

// Clean up
NSNotificationCenter.DefaultCenter.RemoveObserver (observer);

// Strongly-typed notification (if EventArgs generated)
MyClass.Notifications.ObserveDidChange ((sender, args) => {
    Console.WriteLine ($"Changed: {args.NewValue}");
});
```

## Categories / Extensions

```csharp
// Category methods appear as extension methods on the target class
var str = new NSString ("hello");
var result = str.MyExtensionMethod ();
Console.WriteLine ($"Extension: {result}");
```

## Error Handling Checklist

When a test fails, check these in order:

1. **Linker error (undefined symbol)** → Missing `NativeReference` in app `.csproj`
2. **Linker error (field symbol)** → Wrong `[Field]` library name
3. **Selector not found** → Wrong selector string in `[Export]`
4. **Unrecognized selector to class** → Swift factory method; use constructor
5. **Unimplemented initializer** → Need `[DisableDefaultCtor]`; use parameterized constructor
6. **NSInvalidArgumentException** → Wrong parameter type or missing `[NullAllowed]`
7. **Crash with no message** → Likely a Swift precondition failure; check constructor requirements

## Debugging Tips

```bash
# See all ObjC messages (very verbose, but shows selector calls)
export OBJC_PRINT_MESSAGES=YES

# Check if a class exists at runtime (in test code)
var cls = ObjCRuntime.Class.GetHandle ("MyClassName");
Console.WriteLine ($"Class exists: {cls != IntPtr.Zero}");

# Check if a selector exists on a class
var sel = ObjCRuntime.Selector.GetHandle ("myMethod:");
var responds = obj.RespondsToSelector (new ObjCRuntime.Selector ("myMethod:"));
Console.WriteLine ($"Responds to selector: {responds}");
```
