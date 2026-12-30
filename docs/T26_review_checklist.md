# T26 Security and Performance Review

## Fixed
- [x] create_request no longer accepts status from the caller
- [x] Qty and rate validated on the server
- [x] Status changes go to the logger, not the Error Log
- [x] Overdue job rechecks status before creating a ToDo
- [x] Web form message is translatable

## Checked
- [x] get_request and update_status check document permission
- [x] list_requests and report use get_list, page size capped in API
- [x] Guest method (ping) returns no data and is rate limited
- [x] Email template escapes user data
- [x] No raw SQL, print() or console.log found by search
- [x] 6 tests pass

## Pending
- [x] pre-commit (ruff, eslint, prettier)
- [ ] Full manual review of service_request.js

## Added later
- [x] Index on status and request_date
- [x] API key removed from Postman environment file
