var builder = WebApplication.CreateBuilder(args);

builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowBlazor",
        policy => policy
            .WithOrigins("https://localhost:7007") // Blazor frontend
            .AllowAnyMethod()
            .AllowAnyHeader());
});

var app = builder.Build();

app.UseRouting();
app.UseCors("AllowBlazor");

app.MapGet("/delivery", () => "Delivery service is running!");

app.Run();

