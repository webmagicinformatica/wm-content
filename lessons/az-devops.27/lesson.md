# Feature flags with Azure App Configuration

Your team finished a new checkout page a week before the sale. Product wants it live for a few internal users first, then a fifth of customers, and off again instantly if errors rise. Doing that with deployments means several releases and a rollback under pressure. Feature flags let you ship the code once and decide who sees it from a dashboard.

## Deploying is not releasing

A **feature flag** is a named switch that your code checks at run time. The new code path is deployed but stays dark until the flag says otherwise.

- **Deploy** puts code on servers. **Release** makes a feature visible to users. Flags separate the two.
- A **kill switch** is a flag you can turn off to disable a feature in seconds, without a deployment or a rollback.
- Flags enable progressive exposure: internal users first, then a percentage of customers, then everyone.

## Azure App Configuration and the Feature manager

**Azure App Configuration** is a managed store for application settings and feature flags, shared by all instances of an app. In the portal, **Operations > Feature manager** lists your flags. You create a flag with a name, such as `NewCheckout`, an optional label (for example per environment) and a description, then turn it on or off.

A flag that is simply on or off is often not enough. **Feature filters** decide, for each request, whether an enabled flag applies:

| Filter | What it does | Example |
|---|---|---|
| Percentage | On for a random share of evaluations | 10 percent of requests |
| Targeting | On for named users and groups, and a rollout percentage of everyone else | Testers group at 100 percent, everyone else at 20 percent |
| Time window | On only between a start and an end time | A sale banner for one weekend |

Targeting gives each user a **stable** result: the same user keeps seeing the same experience, which a plain percentage filter doesn't promise. You can also exclude users or groups.

## How apps read flags

Apps read flags through the **Feature Management libraries**, available for .NET, Java, Python and JavaScript. The App Configuration provider loads the flags, and the library evaluates them, filters included.

Flags are **refreshed without a restart**. The provider checks App Configuration on a refresh interval and picks up changes, so turning a flag off takes effect within that interval. Check the current documentation for the default interval in your language.

Use a managed identity with the **App Configuration Data Reader** role to connect, instead of a connection string with an access key.

## Worked example in ASP.NET Core

```csharp
builder.Configuration.AddAzureAppConfiguration(options =>
    options.Connect(new Uri("https://octo-app-config.azconfig.io"), new DefaultAzureCredential())
           .UseFeatureFlags());

builder.Services.AddAzureAppConfiguration();
builder.Services.AddFeatureManagement();

var app = builder.Build();
app.UseAzureAppConfiguration();

app.MapGet("/checkout", async (IFeatureManager features) =>
    await features.IsEnabledAsync("NewCheckout") ? "new checkout" : "classic checkout");
```

The first block connects to the store with the app's identity and loads feature flags. The second registers the services. `UseAzureAppConfiguration` adds the middleware that refreshes configuration as requests arrive. The endpoint asks the feature manager whether `NewCheckout` is on for this request. To use the targeting filter, the app must also tell the library who the current user is (a targeting context); the documentation shows how for each language.

In the portal, the team adds a targeting filter to `NewCheckout`: the group `testers` at 100 percent, and a default rollout of 20 percent. Testers always see the new checkout, and about a fifth of other users do. If errors rise, someone turns the flag off and every instance falls back to the classic checkout at the next refresh.

## Variant feature flags and experiments

A **variant feature flag** returns one of several variants instead of just on or off, for example three button colours or two pricing layouts. You allocate users to variants by user, group or percentile. When the app sends telemetry to **Application Insights**, you can compare how each variant performs, which is the basis of an A/B experiment.

## Flag hygiene

Flags are temporary code paths, and old ones become debt.

- Give every flag an **owner** and a planned **removal date** in its description or a tag.
- Remove the flag from the code, and then from the store, once the feature is fully released.
- Keep long-lived operational switches, such as kill switches, clearly named and documented.
- Review the Feature manager list regularly and delete flags nobody uses.

## Try it

1. Create an App Configuration store on the Free tier, named for example `octo-app-config`.
2. In **Feature manager**, create the flag `NewCheckout` and turn it on.
3. Create a new ASP.NET Core app, add the `Microsoft.Azure.AppConfiguration.AspNetCore`, `Microsoft.FeatureManagement.AspNetCore` and `Azure.Identity` packages, and add the code above.
4. Give your own account the **App Configuration Data Reader** role, sign in with `az login`, run the app and open `/checkout`. Turn the flag off and refresh after the interval.
5. Clean up: delete the App Configuration store and its resource group.

## Exam tips

- Feature flags separate deployment from release; a kill switch turns a feature off without redeploying.
- Targeting filters give named users and groups access plus a rollout percentage for everyone else.
- Time window filters turn a feature on only between set times.
- Flags refresh at run time; no restart or redeployment is needed.
- Variant flags with Application Insights telemetry support A/B experiments.

## Key terms

- **Feature flag**: a run-time switch that turns a code path on or off.
- **Feature filter**: a rule that decides whether an enabled flag applies to a request.
- **Targeting context**: the user and groups the app passes to the library for targeting.
- **Variant**: one of several values a variant feature flag can return.
