ALTER TABLE rentals
ADD CONSTRAINT rentals_dates_check
CHECK (return_date is null or return_date >= issue_date);