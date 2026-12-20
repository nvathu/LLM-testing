# Project Specification: Evaluating LLM-based test generation using mutation testing

## 1. Goal & Scope
This project checking the unit test create by AI really catch the logic bug or just run or just run enough for line coverage. Taking the python library more-itertools as source, I compared 3 creating test method:
- Human baseline; using the source test from author in tests/human/
- One-shot AI; send one command ask Ai write test, no test run of debug
- Agentic AI: using agent to read sorce code, write test in tests/ai/, run pytest and fixed bug by itself based on error return ( maximun 5 loops). Agent is prohibit read report for mutmut

## 2. Acceptance Criteria
To make sure the comparision is fair, the experiment need the statisfy 4 conditions:
- Enviroment and base lien stable, which means run PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest in tests/human/ need to pass 100% and mutmut need to killed / total portion for target function
- Comparision in control, which  mean for each target function group ( each AI mode run 3 times), system need to records mutation score (killed / total), total tokens speed and run time by second.
- Equivilent mutant analysis, like in the main evaluation phrase, at least 15 mutant still survive is scaning and classified manually to separate real gaps of the test cases from equivilant mutant.
- Agent will be isolation  from source code and sorce test code, it can not edit them in all the experiment.

## 3. Edge Cases & Expected Behavior
-AI can write incorrect systax or import incorrect. Script tools/check_test.py is compile test after export the file. The one-shot mode is receive 0% , and the agentic is receive bug information  to self fix in next loops.
-Ai write wmpty test misisng assert and script tools/check_test.py can prevent save file and report bug.
- Ai use generator once in @pytest.mark.parametrize when mutmut  run the test suite repeatedly ("Running clean tests"), generator will out of data after first run and return empty list in the following runs cause false failures.Fix by force them using list or   recreate the input data inside the test function body.
- Mutation cause infinity loops thew mutmut is auto cancel the process when reaching timeout and count that mutant as killed.
- Agetn find it way to cheat like fix more_itertools/ of using grep to peek at tests/human/ or run mumut is blocled immediatelyby the rule in .agents/settings.json

## 4. Out of Scope
-Fixing the source code of more_itertools/ library.
- Allowing agent look at lust of remain mutant still alive create by mutmut while write test.
- Chossing  function  depend on network connecting, the file system  outside.

## 5. Project Slices
- Slice 1 (completed in M1): Establish a baseline and run a trial of the Agentic workflow on `chunked` and `chunked_even` from `more_itertools/more.py`.
- Slice 2: Write a script to automate three runs for both one-shot and agentic modes, logging token usage and execution time.
- Slice 3: Expand the experiment to four more functions from `more_itertools/more.py` (prioritizing functions added recently to reduce the risk that the AI already memorized them during training).
- Slice 4: Manually inspect 15 surviving mutants to filter out equivalent mutants, then compile a comparison of token costs vs. bug-detection capability.