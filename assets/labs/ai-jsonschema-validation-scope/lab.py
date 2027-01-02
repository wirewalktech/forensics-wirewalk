"""Fixed hand-authored schemas and objects; no external inputs or references."""
from importlib.metadata import version
from jsonschema import Draft202012Validator, Draft7Validator, FormatChecker
print("jsonschema="+version("jsonschema"))
checks=0
def check(label,actual,expected):
    global checks
    assert actual==expected,(label,actual,expected)
    checks+=1
    print(f"{label}: {actual}")
schema={
    "$schema":"https://json-schema.org/draft/2020-12/schema",
    "type":"object",
    "required":["specimen","source"],
    "properties":{"specimen":{"type":"integer"},"source":{"type":"string","format":"ipv4"}},
    "additionalProperties":False
}
Draft202012Validator.check_schema(schema)
check("check_schema","accepted","accepted")
loose=Draft202012Validator(schema)
strict=Draft202012Validator(schema,format_checker=FormatChecker())
cases=[
    ("documented_address",{"specimen":7,"source":"192.0.2.8"},(True,True)),
    ("not_address",{"specimen":7,"source":"not-an-address"},(True,False)),
    ("not_string",{"specimen":7,"source":24},(False,False)),
    ("missing_source",{"specimen":7},(False,False)),
    ("extra_field",{"specimen":7,"source":"192.0.2.8","extra":"unsupported"},(False,False)),
]
for name,obj,answer in cases:
    check(name,(loose.is_valid(obj),strict.is_valid(obj)),answer)
typo={"type":"string","format":"classroom-unknown-format"}
Draft202012Validator.check_schema(typo)
check("unknown_format_accepted",Draft202012Validator(typo,format_checker=FormatChecker()).is_valid("x"),True)
tuple_schema={"type":"array","prefixItems":[{"type":"integer"},{"type":"string"}],"items":False}
Draft202012Validator.check_schema(tuple_schema)
Draft7Validator.check_schema(tuple_schema)
for name,arr,answer in [
    ("pair",[7,"A"],(True,False)),
    ("reversed",["A",7],(False,False)),
    ("empty",[],(True,True)),
    ("extra",[7,"A",9],(False,False)),
]:
    check("draft_2020_12_vs_7_"+name,(Draft202012Validator(tuple_schema).is_valid(arr),Draft7Validator(tuple_schema).is_valid(arr)),answer)
print(f"{checks} known-answer checks passed.")
