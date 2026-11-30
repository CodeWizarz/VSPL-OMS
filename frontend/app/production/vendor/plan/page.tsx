"use client";
import React, { useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

// Sending to a vendor now starts in Production Entry (At Vendor) and is followed in Vendor Tracking.
export default function PlanVendorDispatchMoved() {
  const router = useRouter();
  useEffect(() => { router.replace("/production/vendor"); }, [router]);
  return (
    <div className="p-8 text-center text-sm text-zinc-500">
      Dispatches are followed in <Link href="/production/vendor" className="font-bold text-blue-600">Vendor Tracking</Link>.
    </div>
  );
}
