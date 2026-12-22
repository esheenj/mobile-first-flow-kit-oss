import test from "node:test";
import assert from "node:assert/strict";
import { FlowError, TEMPLATES, transition } from "../src/flow.mjs";

const cleared = { step: 0, template: "", label: "" };

for (const [index, { id: template }] of TEMPLATES.entries()) {
  const replacement = TEMPLATES[(index + 1) % TEMPLATES.length].id;
  const edited = "Revised synthetic label";

  // Columns are choose, name, review, complete. Each cell lists the only
  // fields that may change; null means that the action must be rejected.
  const matrix = [
    [{ type: "SELECT_TEMPLATE", value: replacement }, [{ template: replacement }, null, null, null]],
    [{ type: "EDIT_LABEL", value: edited }, [null, { label: edited }, null, null]],
    [{ type: "NEXT" }, [{ step: 1 }, { step: 2 }, { step: 3 }, null]],
    [{ type: "BACK" }, [{ step: 0 }, { step: 0 }, { step: 1 }, null]],
    [{ type: "RESET" }, [cleared, cleared, cleared, cleared]]
  ];

  for (const step of [0, 1, 2, 3]) {
    test(`${template}: actions on step ${step} preserve caller inputs`, () => {
      // Going back from review can leave a label even on the first step.
      const before = { step, template, label: `Synthetic ${template}` };
      for (const [input, outcomes] of matrix) {
        const state = { ...before };
        const action = { ...input };
        const expected = outcomes[step];
        if (expected === null) {
          assert.throws(() => transition(state, action), FlowError, input.type);
        } else {
          const result = transition(state, action);
          assert.notStrictEqual(result, state, input.type);
          assert.deepEqual(result, { ...before, ...expected }, input.type);
        }
        assert.deepEqual(state, before, `${input.type} mutated the state`);
        assert.deepEqual(action, input, `${input.type} mutated the action`);
      }
    });
  }
}
