# Acuiti Labs Sapphire - Admin Panel Guide

## 🎯 Accessing the Admin Panel

**Admin Panel URL:** https://mobile-briefcase.preview.emergentagent.com/api/admin

Simply open this URL in your web browser to access the content management interface.

---

## 📝 How to Manage Content

### Overview
The admin panel provides a user-friendly interface to manage all content that appears in the mobile app:
- **Company Narratives** - Elevator pitches, positioning statements, value propositions
- **Services** - SAP BRIM, Q2C, CPQ, Subscription Billing, etc.
- **Products** - Accelerators and product offerings
- **Clients** - Client success stories grouped by industry
- **Event Messages** - Sapphire-specific talking points and priorities

---

## 🔧 Managing Each Content Type

### Adding New Content
1. Click on the relevant tab (Narratives, Services, Products, etc.)
2. Click the **"+ Add New"** button
3. Fill in all required fields (marked with *)
4. Add tags by typing and clicking "Add"
5. For lists (like Key Features), click "+ Add Item" to add multiple entries
6. Click **"Save"** when done

### Editing Existing Content
1. Find the content card you want to edit
2. Click the **"Edit"** button
3. Make your changes
4. Click **"Save"**

### Deleting Content
1. Find the content card you want to delete
2. Click the **"Delete"** button
3. Confirm the deletion

---

## 📋 Field Descriptions by Content Type

### Company Narratives
- **Title**: Name of the narrative (e.g., "Acuiti Labs Elevator Pitch")
- **Content**: The full narrative text
- **Category**: Choose from Elevator Pitch, Positioning, or Value Proposition
- **Tags**: Keywords for searchability (q2c, sap, consulting, etc.)

### Services
- **Service Name**: Name of the service (e.g., "SAP BRIM Implementation")
- **Short Description**: Brief one-line description
- **Full Description**: Detailed explanation of the service
- **Key Features**: List of main features (one per line)
- **Tags**: Keywords for searchability

### Products & Accelerators
- **Product Name**: Name of the product/accelerator
- **Description**: What the product does
- **Key Differentiators**: What makes it unique (list)
- **Use Cases**: When to use it (list)
- **Tags**: Keywords for searchability

### Clients
- **Client Name**: Company name
- **Industry**: Industry vertical (Telecommunications, Utilities, etc.)
- **Use Case Summary**: Success story or project description
- **Services Provided**: List of services delivered to this client
- **Tags**: Keywords for searchability

### Event Messages
- **Title**: Message heading
- **Content**: Full message content
- **Priority**: High (red), Medium (orange), or Low (green)
- **Tags**: Keywords for searchability

---

## 💡 Tips for Content Management

### Tags
- Keep tags lowercase and consistent
- Use relevant keywords: q2c, sap, brim, cpq, telecom, utilities, etc.
- Tags improve search functionality in the mobile app

### Content Length
- **Elevator Pitches**: 2-3 sentences
- **Service Descriptions**: 2-3 paragraphs
- **Use Cases**: 3-5 sentences
- Keep content concise for mobile viewing

### Priority Levels (Event Messages)
- **High**: Critical information (red badge) - appears at top of home screen
- **Medium**: Important but not urgent (orange badge)
- **Low**: Good to know (green badge)

---

## 🔄 Content Updates Reflect Immediately

Changes made in the admin panel are immediately available in the mobile app:
- Mobile app refreshes content on pull-down
- No app restart needed
- Changes sync in real-time

---

## 🚀 Quick Workflow for Sapphire Prep

1. **Review Existing Content** - Check all tabs to see current placeholder content
2. **Update Company Narratives** - Replace with your actual elevator pitch and positioning
3. **Update Services** - Add/edit service descriptions with current capabilities
4. **Update Products** - Update accelerator information with latest features
5. **Update Clients** - Add real client success stories (remove sensitive info)
6. **Update Event Messages** - Add Sapphire 2025 specific talking points
7. **Test in Mobile App** - Pull to refresh and verify all changes

---

## ⚠️ Important Notes

- **No Authentication**: Admin panel is open access - use in trusted environment
- **Real Database**: All changes directly update the production database
- **No Undo**: Delete actions are permanent - double check before deleting
- **Mobile First**: Content should be optimized for mobile viewing

---

## 🆘 Troubleshooting

**Problem**: Changes not showing in mobile app
**Solution**: Pull down to refresh the screen in the mobile app

**Problem**: Can't save content
**Solution**: Check that all required fields (*) are filled in

**Problem**: Admin panel won't load
**Solution**: Verify backend URL is accessible: https://mobile-briefcase.preview.emergentagent.com/api/

---

## 📞 Support

For technical assistance or questions about the admin panel, refer to the main project documentation or contact your development team.

**Admin Panel URL (Bookmark This):** 
https://mobile-briefcase.preview.emergentagent.com/api/admin
