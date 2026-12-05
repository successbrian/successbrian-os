-- Initiative Creation Template
-- Replace the values in <> with actual data

INSERT INTO public.initiatives
(name, description, type, status, lead_agent, created_by, budget_amount, budget_spent, budget_period, currency)
VALUES
('<initiative_name>', '<description>', '<type>', '<status>', '<lead_agent>', '<created_by>', 0, 0, '<budget_period>', '<currency>')
RETURNING id;

-- Example:
-- INSERT INTO public.initiatives
-- (name, description, type, status, lead_agent, created_by, budget_amount, budget_spent, budget_period, currency)
-- VALUES
-- ('Network Marketing', 'Top-level initiative for network marketing businesses the user represents as an independent distributor.', 'ongoing', 'active', 'altair', 'altair', 0, 0, 'one_time', 'USD')
-- RETURNING id;