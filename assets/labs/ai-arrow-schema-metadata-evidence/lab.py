"""Native PyArrow comparisons on tiny generated tables, including an in-memory IPC roundtrip."""
import hashlib, sys
import pyarrow as pa
assert pa.__version__=="25.0.1"
print("Python",sys.version.split()[0],"PyArrow",pa.__version__)
schema = pa.schema([pa.field("specimen",pa.int64(),nullable=False),pa.field("score",pa.int64(),metadata={b"unit":b"points"})],metadata={b"label_policy":b"rev-A"})
table=pa.Table.from_arrays([pa.array([101,102]),pa.array([4,7])],schema=schema)
change=table.replace_schema_metadata({b"label_policy":b"rev-B"})
strip=table.replace_schema_metadata(None)
field_schema=pa.schema([schema.field(0),schema.field(1).with_metadata({b"unit":b"counts"})],metadata=schema.metadata)
field_change=pa.Table.from_arrays(table.columns,schema=field_schema)
values=pa.Table.from_arrays([pa.array([101,102]),pa.array([4,8])],schema=schema)
reordered=table.take(pa.array([1,0]))
tests=[("metadata_changed",change,True,False,True,False),
       ("metadata_removed",strip,True,False,True,False),
       ("field_metadata_changed",field_change,True,False,True,False),
       ("value_changed",values,True,True,False,False),
       ("row_order_changed",reordered,True,True,False,False)]
for name,x,s,sstrict,t,tstrict in tests:
    got=(schema.equals(x.schema),schema.equals(x.schema,check_metadata=True),table.equals(x),table.equals(x,check_metadata=True))
    assert got==(s,sstrict,t,tstrict),(name,got)
    print(name, "schema_default/schema_strict/table_default/table_strict:", *map(int,got))
def serialize(t):
    sink=pa.BufferOutputStream()
    with pa.ipc.new_stream(sink,t.schema) as w: w.write_table(t)
    return sink.getvalue()
a,b=serialize(table),serialize(change)
assert hashlib.sha256(a.to_pybytes()).digest()!=hashlib.sha256(b.to_pybytes()).digest()
print("serialized stream hashes differ")
restored=pa.ipc.open_stream(a).read_all()
assert restored.equals(table,check_metadata=True)
print("baseline IPC roundtrip strict equality=1")
assert pa.ipc.open_stream(b).read_all().schema.metadata==change.schema.metadata
print("changed IPC roundtrip retains metadata rev-B")
print("8 known-answer checks passed (5 four-flag comparisons plus 3 assertions).")
