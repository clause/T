from collections.abc import Mapping, Sequence
from typing import Annotated, Literal

from pydantic import BaseModel, Field

type Identifier = Annotated[str, Field(min_length=1)]
type Label = Annotated[str, Field(min_length=1)]


class Program(BaseModel, frozen=True):
    tag: Literal["program"] = "program"
    parameters: Sequence[Identifier]
    body: Term


type Type = Annotated[
    Arrow | Int | Trivial | Record,
    Field(discriminator="tag"),
]


class Arrow(BaseModel, frozen=True):
    tag: Literal["arrow"] = "arrow"
    domain: Type
    codomain: Type


class Int(BaseModel, frozen=True):
    tag: Literal["int"] = "int"


class Trivial(BaseModel, frozen=True):
    tag: Literal["trivial"] = "trivial"


class Record(BaseModel, frozen=True):
    tag: Literal["record"] = "record"
    fields: Mapping[Label, Type]


type Term = Annotated[
    Ascription
    # Lambda
    | Reference
    | Abstraction
    | Application
    # Int
    | Immediate
    | Primitive
    | Branch
    # Trivial
    | Sole
    # Record
    | Construct
    | Select,
    Field(discriminator="tag"),
]


class Ascription(BaseModel, frozen=True):
    tag: Literal["ascription"] = "ascription"
    annotation: Type
    target: Term


class Reference(BaseModel, frozen=True):
    tag: Literal["reference"] = "reference"
    name: Identifier


class Abstraction(BaseModel, frozen=True):
    tag: Literal["abstraction"] = "abstraction"
    parameter: Identifier
    body: Term


class Application(BaseModel, frozen=True):
    tag: Literal["application"] = "application"
    target: Term
    argument: Term


class Immediate(BaseModel, frozen=True):
    tag: Literal["immediate"] = "immediate"
    value: int


class Primitive(BaseModel, frozen=True):
    tag: Literal["primitive"] = "primitive"
    operator: Literal["+", "-", "*"]
    left: Term
    right: Term


class Branch(BaseModel, frozen=True):
    tag: Literal["primitive"] = "primitive"
    operator: Literal["<", "=="]
    left: Term
    right: Term
    consequent: Term
    otherwise: Term


class Sole(BaseModel, frozen=True):
    tag: Literal["sole"] = "sole"


class Construct(BaseModel, frozen=True):
    tag: Literal["construct"] = "construct"
    fields: Mapping[Identifier, Term]


class Select(BaseModel, frozen=True):
    tag: Literal["select"] = "select"
    target: Term
    key: Label
