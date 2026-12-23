export type Action = 'PREPARE DRAFT'|'SEND TO HUMAN'|'ignore_spam'|string;
export type TicketResponse = {thread_id:string;ticket_id:string|number|null;action:Action;reason:string;awaiting_human?:boolean;review_request?:unknown;next?:string[]};
export type Ticket = TicketResponse & {subject:string;body:string;status?:string;latest?:unknown};
export type ReviewResult = {thread_id:string;ticket_id:string|number|null;decision:'approve'|'edit'|'reject';status:'resolved'|'rejected'};
