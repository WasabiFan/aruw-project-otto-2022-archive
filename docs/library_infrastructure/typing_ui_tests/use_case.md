
# UI test use-case

With advanced Python type-checking tools now common and expressive syntax for generics and bounds
available, it is increasingly feasible to write Python interfaces which take advantage of static
type-checking for catching mistakes early in development.

I have recently found myself leaning heavily into patterns seen in strongly, statically-typed
languages with expressive type systems such as Rust. Typestate representations for specialized
variants of objects or partial application, measurement units, and reference frames have worked well
for me in Python. However, if I'm designing such an interface, I want to ensure two things:

- The typing does indeed enforce the conditions I expect
- My type-checker configuration will catch typing violations 

This code sample was my approach to addressing the above needs.

## Concrete example

Consider the following class used to represent a measurement in inches, mirroring the ["newtype"
pattern](https://doc.rust-lang.org/rust-by-example/generics/new_types.html) in languages like Rust:

```python
from dataclasses import dataclass

@dataclass
class Inches:
    value: int

    def __add__(self, other: 'Inches') -> 'Inches':
        return Inches(self.value + other.value)
```

This class can be used as follows:

```python
>>> a = Inches(5)
>>> # add two Inches measurements
>>> b = a + Inches(2)
>>> b
Inches(value=7)
```

If we were to accidentally add the `Inches` value to an untyped number, we'd get a runtime error:

```
>>> c = a + 2
AttributeError: 'int' object has no attribute 'value'
```

As currently written, this is good: the class has protected us from adding a value without explicit
units. However, what happens when we add `Inches` and `Centimeters`?

```python
>>> d = a + Centimeters(5)
>>> d
Inches(value=10)
```

There was no runtime error, because both classes have a `value` property. Fortunately, a
type-checker like Pyright would be able to identify this error at the usage site:

```
Operator "+" not supported for types "Inches" and "Centimeters"
```

With the type-checker, our strongly-typed wrapper class is a fairly robust safeguard against unit
confusion.

**Since I consider this type-checked behavior to be a feature of my library, I want to cover it with
automated tests documenting the functionality and protecting against regressions. The helpers in
this repo are designed to aid in that goal.**
