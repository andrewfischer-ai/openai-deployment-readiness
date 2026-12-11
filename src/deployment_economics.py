# Business assumptions
productivity_value = 6_000_000
adoption_rate = 0.75
success_rate = 0.90
realization_rate = 0.40

# Cost assumptions
implementation = 350_000
maintenance = 120_000
security = 60_000
training = 75_000
management = 100_000
model_cost = 9_600

#Scalability Assumptions
Employees = 500
Requests_per_employee_per_day = 10
Operating_hours_per_day = 8
Average_request_processing_time_in_seconds = 5
Peak_demand_multiplier = 10
Working_days_per_month = 20
Input_tokens_per_request = 2000
Output_tokens_per_request = 500

# Financial calculations
realized_value = productivity_value * adoption_rate * success_rate * realization_rate

annual_model_cost = model_cost * adoption_rate

annual_cost = maintenance + security + training + management + annual_model_cost

annual_net = realized_value - annual_cost

first_year_net = annual_net - implementation

if annual_net > 0:
    payback_months = implementation / annual_net * 12
else:
    payback_months = None

first_year_roi = first_year_net / (implementation + annual_cost)

#Scalability calculations
Requests_per_day = Employees * Requests_per_employee_per_day
Average_requests_per_hour = Requests_per_day / Operating_hours_per_day
Average_requests_per_minute = Average_requests_per_hour / 60
Average_requests_per_second = Average_requests_per_minute / 60
Average_concurrent_requests = Average_requests_per_second * Average_request_processing_time_in_seconds
Peak_requests_per_second = Average_requests_per_second * Peak_demand_multiplier
Peak_concurrent_requests = Peak_requests_per_second * Average_request_processing_time_in_seconds
Peak_tokens_per_minute = Peak_requests_per_second * (Input_tokens_per_request + Output_tokens_per_request) * 60


# Display financial results
print("AI DEPLOYMENT BUSINESS CASE")
print("-" * 45)

print(f"Annual realized value:  ${realized_value:,.2f}")
print(f"Annual recurring cost:  ${annual_cost:,.2f}")
print(f"Annual net benefit:     ${annual_net:,.2f}")
print(f"First-year net benefit: ${first_year_net:,.2f}")
if payback_months is not None:
    print(f"Payback period: {payback_months:.2f} months")
else:
    print("Payback period: No payback")
print(f"First-year ROI:         {first_year_roi:.2%}")

operating_break_even = annual_cost / (
    productivity_value * adoption_rate * success_rate
)

first_year_break_even = (annual_cost + implementation) / (
    productivity_value * adoption_rate * success_rate
)

print(f"Operating break-even: {operating_break_even:.2%}")
print(f"First-year break-even: {first_year_break_even:.2%}")

#Display scalability results
print("\nSCALABILITY ANALYSIS")
print("-" * 45)
print(f"Requests per day: {Requests_per_day:,.0f}")
print(f"Average requests per hour: {Average_requests_per_hour:,.2f}")
print(f"Average requests per minute: {Average_requests_per_minute:,.2f}")
print(f"Average requests per second: {Average_requests_per_second:,.4f}")
print(f"Average concurrent requests: {Average_concurrent_requests:,.2f}")
print(f"Peak requests per second: {Peak_requests_per_second:,.4f}")
print(f"Peak concurrent requests: {Peak_concurrent_requests:,.2f}")
print(f"Peak tokens per minute: {Peak_tokens_per_minute:,.0f}")