- Always use clean code
- Do not use globals, prefer injection instead
- Do not add docstring that does not add information not in the signature
- Where code needs sectioning, extract methods or functions and call them. Do not section by comments.
- Do not add comments to explain what a piece of code does — you can instead extract it to a function with clear 
  signatures. When it might be unclear *why* a piece of code is needed, add a comment explaining — again *why* and not *what* it is.
- Use clean architecture — any code that exits the app should have an ABC port and specific implementations. 
  In general, each port has a top-level dir containing base classes and implementations (for example, data_access/ with base/ and sql/ subdirs).
- Add logs where it fits. Add it in pairs: a present-progressive log when starting an action and a past-simple log when it is done.
- Follow Ask-for-Forgiveness-not-for-Permission: if the function fails, do not return a sentinel but raise an error. 
  Do not log before raising an error, instead logging it when it is caught
- Uncaught exceptions are always an ERROR log, or CRITICAL if they fail the whole app. WARNING level logs are for 
  errors caused by external states that can be managed (bad user input, skipped corrupted data, etc.)
- Avoid `utils` dir or `utils` in naming, in general.
- Use google-style docstrings
- Do not use `__init__.py` files, and always use absolute imports.
- Lower level functions and private functions should be written below higher level and public functions
- Add any new tests needed for new code before you finish
- Ensure all unit tests pass before finishing
- Add a commit when you finish a run