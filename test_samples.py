import json
from pathlib import Path
from creatorvoice import generate_reply, load_config

root = Path(__file__).parent
config = load_config(root / "config.json")
cases = json.loads((root / "sample_chats.json").read_text(encoding="utf-8"))

for case in cases:
    result = generate_reply(case["fan_message"], case.get("chat_history", ""), config)
    expected = case["engine_output"]
    passed = (
        result["reply"] == expected["reply"]
        and result["handoff"] == expected["handoff"]
        and result["reason"] == expected["reason"]
    )
    print(f'{"PASS" if passed else "FAIL"}: {case["sample"]}')
    if not passed:
        print(" expected:", expected)
        print(" actual:  ", result)
