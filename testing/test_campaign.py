from models.campaign import Campaign


campaign = Campaign(
    1,
    "Blood Donation Campaign",
    "Blood Donation",
    "2026-10-20",
    "Benha Hospital",
    "Help save lives"
)

print("Campaign created successfully!")

campaign.display_info()

print("\nAdding volunteer...")
print(campaign.add_volunteer(101))

campaign.display_info()

print("\nRemoving volunteer...")
print(campaign.remove_volunteer(101))

campaign.display_info()

print("\nSaving campaign...")
campaign.save()

print("Campaign saved successfully!")