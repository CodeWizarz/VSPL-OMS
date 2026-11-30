"""DC Software <-> OMS vendor dispatch sync.

A VendorDispatchIntent is SCM's plan to send pieces of a work order to a vendor. DC Software turns it into
a Delivery Challan and reports each step back (DC created, gate out, gate in, store verified); OMS follows
it through to a normal vendor trip. Nothing here touches production counts: the trip itself still goes
through VendorTripService.
"""
import uuid
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.sql import func

from app.core.database import Base, GUID

# v2: PLANNED (Requested) -> DC_CREATED -> AT_VENDOR (Security out) -> SECURITY_IN (Inside) -> RECEIVED (Store entry,
# pieces landed at the receive gate) -> MRB_DONE -> APPROVED (SCM).   CANCELLED only from PLANNED.
INTENT_STATUSES = ("PLANNED", "DC_CREATED", "AT_VENDOR", "SECURITY_IN", "RECEIVED", "MRB_DONE", "APPROVED", "CANCELLED")


class VendorDispatchIntent(Base):
    __tablename__ = "vendor_dispatch_intents"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    work_order_id = Column(GUID, ForeignKey("work_orders.id"), nullable=False, index=True)
    stage = Column(String(50), nullable=False)                    # the gate the pieces leave from
    source_state = Column(String(20), nullable=True)              # UNPROCESSED / COMPLETED
    qty = Column(Integer, nullable=False)                         # pieces planned
    vendor_name = Column(String(200), nullable=True)               # entered by Stores in DC Software, comes back with dc-created
    process_name = Column(String(200), nullable=True)
    target_return_stage = Column(String(50), nullable=False)      # the gate SCM says the pieces come back to
    remarks = Column(String(1000), nullable=True)
    expected_return_date = Column(Date, nullable=True)

    status = Column(String(20), default="PLANNED", nullable=False, index=True)
    dc_number = Column(String(100), nullable=True, index=True)
    dc_id = Column(String(100), nullable=True)
    dc_date = Column(String(40), nullable=True)
    placeholder_dc = Column(String(100), nullable=True)           # the trip's DC number until DC Software creates the real DC
    trip_id = Column(GUID, ForeignKey("vendor_dispatches.id"), nullable=True)

    # Store entry -> pieces landed at the receive gate
    received_qty = Column(Integer, default=0, nullable=False)
    received_at = Column(DateTime(timezone=True), nullable=True)
    # MRB for the received pieces (v2). applicable=False: they came back as already-completed stock, nothing to review.
    mrb_applicable = Column(Boolean, nullable=True)
    mrb_baseline = Column(Text, nullable=True)                    # JSON: MRB ids at the receive gate before the pieces landed
    attributed_qty = Column(Integer, default=0, nullable=False)   # pieces of later gate entries claimed for this dispatch
    reviewed_ok = Column(Integer, default=0, nullable=False)
    reviewed_reject = Column(Integer, default=0, nullable=False)
    reviewed_scrap = Column(Integer, default=0, nullable=False)
    mrb_done_at = Column(DateTime(timezone=True), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    approved_by = Column(GUID, ForeignKey("users.id"), nullable=True)
    approved_by_name = Column(String(200), nullable=True)

    planned_by = Column(GUID, ForeignKey("users.id"), nullable=True)
    planned_by_name = Column(String(200), nullable=True)
    planned_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # did DC Software get the request? (a failure never blocks planning; SCM can resend)
    dc_notified_at = Column(DateTime(timezone=True), nullable=True)
    dc_notify_error = Column(String(500), nullable=True)
    dc_notify_attempts = Column(Integer, default=0, nullable=False)

    dc_created_at = Column(DateTime(timezone=True), nullable=True)
    out_at = Column(DateTime(timezone=True), nullable=True)
    security_in_at = Column(DateTime(timezone=True), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)
    cancel_reason = Column(String(500), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())


class DcIntegrationEvent(Base):
    """Every event DC Software sent that OMS has applied. Replaying an event_id changes nothing."""
    __tablename__ = "dc_integration_events"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    event_id = Column(String(100), nullable=False, unique=True, index=True)
    event_type = Column(String(40), nullable=False)
    intent_id = Column(GUID, nullable=True, index=True)
    received_at = Column(DateTime(timezone=True), server_default=func.now())


class DcIntentReview(Base):
    """An MRB ticket claimed by a dispatch: the production entry at the receive gate that covers the pieces the
    vendor sent back. One MRB ticket belongs to at most one dispatch."""
    __tablename__ = "dc_intent_reviews"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    intent_id = Column(GUID, ForeignKey("vendor_dispatch_intents.id"), nullable=False, index=True)
    mrb_id = Column(GUID, ForeignKey("mrb_reviews.id"), nullable=False, unique=True)
    qty = Column(Integer, default=0, nullable=False)             # pieces of that ticket counted for this dispatch
    applied = Column(Boolean, default=False, nullable=False)     # its final decision has been added to the dispatch
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class DcOutboundEvent(Base):
    """A message OMS sends to DC Software (mrb-result, scm-approval). Kept until DC Software has taken it, so a
    DC outage never loses one. Events of one dispatch go out in order."""
    __tablename__ = "dc_outbound_events"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    event_id = Column(String(100), nullable=False, unique=True, index=True)
    event_type = Column(String(40), nullable=False)
    intent_id = Column(GUID, ForeignKey("vendor_dispatch_intents.id"), nullable=False, index=True)
    payload = Column(Text, nullable=False)
    status = Column(String(10), default="PENDING", nullable=False, index=True)   # PENDING / SENT
    attempts = Column(Integer, default=0, nullable=False)
    last_error = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    sent_at = Column(DateTime(timezone=True), nullable=True)
