# HBntory

## Summary

This document is to outline the approach to implementing the HBntory architecture. The main purpose of this project is to build an inventory management system that contains two key areas. The Backoffice which is used by authenticated internal users and the Client Web Interface where external users can ask questions about products.

## Context and Problem Statement

The fictional company has several physical branches. Each branch can hold stock for different products.

Products are managed by an external product system. The application must not store product names, descriptions, prices, or metadata in the Backoffice database. The Backoffice database will only store local system data, such as users, branches, and stock quantities associated with product identifiers.

An external Product API is provided as a Docker container. This API is read-only and allows us to:

- List available products.
- Get the details of a specific product.

The system must use this Product API whenever product information is required.

## Technical Decisions

For this project, we’ve split this project into two distinct services, with a total of 3 distinct inferfaces.

- **Backoffice:** Contains the common users, admin user, product identification and stock information
  - **Common User Interface:** For Common Users to interact with and update stock information
  - **Admin User Interface:** For the Admin User to interact with and update user information
- **Client Web Interface:** Contains a web page where external users can ask questions to an AI model. This model is then able to access database and API information via an MCP server to provide information back to the external client.

## System Database

The system will have one local database consisting of 4 tables:

- Users
- Branch
- Stock
- Products

It’s important to note that the only Products attribute will be Product ID. Any other information on the available products will only be retrieved via the provided API.

![Database ER diagram](images/database-er-diagram.png)

## Proposed Common User Flow Architecture

![Common User flow](images/common-user-flow.png)

The proposed flow for a Common User would be them logging in from a portal to which they have to provide an id and password. Once they are properly authenticated and authorised, they will arrive on a landing page where they will have access to add and remove stock of any product of a specific branch that they are assigned to.

## Proposed Admin Interface Flow Architecture

![Admin User flow](images/admin-user-flow.png)

The proposed flow for an Admin User would be them logging in from a portal to which they have to provide a username and password. Once they are properly authenticated and authorised, they will arrive on a landing page where they will have access to add, remove and edit any common users across all available branches.

## Proposed Client Interface Flow Architecture

![Client Interface flow](images/client-interface-flow.png)

The proposed roadmap for the Client Interface would be the external user would access a webpage with a search input. This input will allow them to ask natural language questions. Once submitted, the question will be sent to the AI Query service via a REST API. The service will contain a number of AI agents which will be able to interpret the question and attempt to retrieve information from either the Product API and/or the local database. The AI Query service will only be able to access these resources via an MCP server. Once retrieved, the AI Query service will send an answer back to be displayed to the external user that asked the question.

## Technologies/Stack Decisions

| Technology | Will implement | May implement | Will not implement |
| --- | --- | --- | --- |
| **Database Schema** | PostgreSQL | | mySQL |
| **Frontend Rendering** | React | REST + HTML/CSS/JS | Server-Side Rendering |
| **AI Query Communication** | REST API | | Web Socket |
| **Database Deployment** | Docker Container | | Local |
| **AI Model** | Ollama | Qwen | |

### Database Schema

- **PostgreSQL** *(Will implement)*
  - More commonly used in the industry and useful to learn
  - Can store objects
  - More flexible
- **mySQL** *(Will not implement)*
  - Simpler to use and easier to learn

### Frontend Rendering

- **REST + HTML/CSS/JS** *(May implement)*
  - Simplest to implement and only requires basic web dev knowledge
  - *Will use if React is too complicated to learn*
- **React** *(Will implement)*
  - Will be useful to learn and good experience
  - Streamlines HTML/CSS and JS
  - Is faster to implement if knowledgeable on
- **Server-Side Rendering** *(Will not implement)*
  - Can use one language (Python) the whole time
  - Will load the web page without having to wait for JS to load in browser

### AI Query Communication

- **REST API** *(Will implement)*
  - Simpler to implement
  - Will provide necessary information as chat history does not need to be recorded
- **Web Socket** *(Will not implement)*
  - Will make for a more interactive chat-like experience

### Database Deployment

- **Local** *(Will not implement)*
  - Easier to deploy initially. Don’t have to worry about much setup
- **Docker Container** *(Will implement)*
  - Will ensure versioning and dependencies are the same across all team members’ machines

### AI Model

- **Ollama** *(Will implement)*
  - Free
  - Useful for chats
  - Easy to implement
- **Qwen** *(May implement)*
  - Free
  - Useful for reasoning and finding answers

## Minimum Viable Product

The mandatory features that will be implemented first are:

- Database which contains the relationships between Users, Branches, Stock and Product Identification
- Simple webpages for Common Users, Admin User and External Users.
- A login that requires authentication and authorisation for Common Users and Admin User to have access to their functions
- Ability for Common Users to remove and add products to stock of their branch
- Ability for Admin User to update details of Common Users

Secondary Priorities:

- A login that requires authentication and authorisation for Common Users and Admin User to have access to their functions
- Ability for customer to make a query and receive agentic response of product and stock information

If Time Allows:

- Implement Web Sockets to make External User queries more conversational
- Web Page Visuals
- Extra AI Agents
