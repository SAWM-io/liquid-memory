# A stale MCP tool after a grant is removed

## What I checked

On 26 December 2026, [@recued](https://github.com/PrefectHQ/fastmcp/discussions/7824#discussioncomment-20774532) checked Recued 26.12.26 with the same MCP endpoint and contract. A test client ran `initialize` and `tools/list` before granting one recipe, after granting it and after removing the grant. The lists had 3, 4 and 3 names.

## How to repeat it

Run this in Python 3. Each row is a complete list for the same connection. Only the names are fictional. No server or packages are needed.

```python
snapshots = [
    ["find_book", "list_shelves", "read_book"],
    ["borrow_book", "find_book", "list_shelves", "read_book"],
    ["find_book", "list_shelves", "read_book"],
]

merged = set()
for names in snapshots:
    merged.update(names)
    replaced = set(names)
    print(len(merged), len(replaced), sorted(merged - replaced))

assert replaced == set(snapshots[0])
assert merged - replaced == {"borrow_book"}
```

## Evidence and limits

On 1 January 2027 we ran the block with Python 3.9.6. The columns show the merged count, the replacement count and the stale names.

```text
3 3 []
4 4 []
4 3 ['borrow_book']
```

Merging kept `borrow_book` because the final list had no instruction to delete it. Replace only this connection’s snapshot once all pages arrive. A partial list cannot establish that a tool disappeared.

Codex helped write and check this offline replay. It tests two ways to index names. It makes no tool calls and does not test FastMCP, Liquid Memory or Basira.
