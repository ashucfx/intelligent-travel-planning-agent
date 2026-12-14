"""Deterministic itinerary constraint validation."""

from collections import Counter

from app.models import Itinerary, ResearchSource, TravelRequest, ValidationReport


def validate_itinerary(
    request: TravelRequest, itinerary: Itinerary, research: list[ResearchSource]
) -> ValidationReport:
    """Check dates, pace, duplicate activities, source support, and budget assumptions."""
    errors: list[str] = []
    warnings: list[str] = []
    expected_dates = [
        request.start_date.fromordinal(request.start_date.toordinal() + offset)
        for offset in range(request.duration_days)
    ]
    actual_dates = [day.date for day in itinerary.days]
    if actual_dates != expected_dates:
        errors.append("Itinerary must include every trip date exactly once and in order.")

    max_activities = {"relaxed": 3, "balanced": 4, "packed": 6}[request.pace]
    for day in itinerary.days:
        if len(day.activities) > max_activities:
            errors.append(f"{day.date}: {request.pace} pace allows at most {max_activities} activities.")

    names = [activity.name.casefold().strip() for day in itinerary.days for activity in day.activities]
    duplicates = [name for name, count in Counter(names).items() if count > 1]
    if duplicates:
        errors.append("Repeated activities: " + ", ".join(sorted(set(duplicates))))

    known_urls = {str(source.url) for source in research}
    referenced_urls = set(itinerary.research_source_urls)
    for day in itinerary.days:
        for activity in day.activities:
            referenced_urls.update(activity.source_urls)
            if activity.factual_claims and not activity.source_urls:
                errors.append(f"Factual claims for '{activity.name}' have no source URL.")
            unsupported = [str(url) for url in activity.source_urls if str(url) not in known_urls]
            if unsupported:
                errors.append(f"Activity '{activity.name}' cites URLs absent from retrieved research.")
            if activity.estimated_cost and not activity.estimated_cost.source_urls:
                errors.append(f"Cost estimate for '{activity.name}' has no supporting source.")
            elif activity.estimated_cost:
                unknown_cost_sources = [url for url in activity.estimated_cost.source_urls if str(url) not in known_urls]
                if unknown_cost_sources:
                    errors.append(f"Cost estimate for '{activity.name}' cites an unverified source URL.")
                if not activity.estimated_cost.is_estimate:
                    errors.append(f"Cost for '{activity.name}' must be labeled as an estimate.")
    if any(str(url) not in known_urls for url in referenced_urls):
        errors.append("Itinerary cites one or more URLs absent from retrieved research.")

    if request.budget is not None:
        estimates = [
            activity.estimated_cost
            for day in itinerary.days
            for activity in day.activities
            if activity.estimated_cost is not None
        ]
        if not estimates:
            warnings.append("No sourced activity cost ranges were available to assess the budget.")
        elif any(cost.currency != request.currency for cost in estimates):
            warnings.append("Some estimated activity costs use a currency different from the requested budget.")
        else:
            estimated_total = sum((cost.maximum for cost in estimates), start=0)
            if estimated_total > request.budget:
                warnings.append("Sourced activity cost ranges alone may exceed the stated budget; lodging and transport are excluded.")
    if not research:
        warnings.append("No research sources were available; factual claims should be treated as unverified.")
    if not itinerary.assumptions:
        warnings.append("The itinerary does not state assumptions; review practical details before relying on it.")
    return ValidationReport(valid=not errors, errors=errors, warnings=warnings)
