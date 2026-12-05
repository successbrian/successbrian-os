# Permission Map — K11-ALPHA people_unified DB

successbrian: CAN people.people, people.emails, people.phones, people.addresses | CANNOT public.msv_queue (gamma_fleet)
postgres (127.0.0.1): CAN everything + msv_queue, msv_results
memory_writer: CAN people.emails, people.phones
gamma_fleet: OWNER msv_queue, msv_results

Key: enrichment-people cron cannot read msv_queue. Use people.people fallback.
