"""Offline simulation. No subprocess or account needed."""
import init
db = {"agent":{}, "squad":{}, "runtime":{"r":{"id":"r"}}}
members = {}
def fake(kind, action, *a):
    if action == "list":
        return list(db[kind].values())
    if action == "get":
        return db[kind][a[0]]
    if action == "member":
        if a[0] == "list":
            return members[a[1]]
        mid = a[a.index("--member-id")+1]
        assert all(m["member_id"] != mid for m in members[a[1]])
        members[a[1]].append(dict(member_id=mid,member_type="agent",role=a[-1]))
        return {}
    assert action == "create"
    obj = {k[2:].replace("-","_"):v for k,v in zip(a[::2],a[1::2])}
    key = obj["id"] = obj["name"]
    assert key not in db[kind]
    if kind == "squad":
        obj["leader_id"] = obj.pop("leader")
        members[key] = [dict(member_id=obj["leader_id"],member_type="agent",role="leader")]
    db[kind][key] = obj
    return obj

init.cli = fake
assert init.run("r",False) == 24 and not db["agent"]
init.run("r",True)
assert len(db["agent"]) == 12 and sorted(map(len,members.values())) == [3,9]
assert init.run("r",True) == 0
members["Olympus"].pop()
assert init.run("r",True) == 1
db["agent"]["Zeus"]["instructions"] = "different"
try:
    init.run("r",True)
except ValueError as err:
    assert "Zeus" in str(err)
else:
    raise AssertionError
print("PASS")
