import express from "express";

const app = express();
app.use(express.json());

app.post("/place-order", async(req, res) => {
    try{
        const {userId, restaurantId, items} = req.body;

        // Get user info
        const userResponse = await axios.get('http://user-service:5000/users/${userId}');

        // Get restaurant info
        const restaurantResponse = await axios.get('http://restaurant-service:5000/restaurants/${restaurantId}');

        // Create orders
        const orderResponse = await axios.post('http://order-service:5000/orders',
            {
                userId,
                restaurantId,
                items
            }
        );

        // assign delivery
        const deliveryResponse = await axios.post('http://delivery-service:5000/deliveries',
            {
                orderId: orderResponse.data.id,
                address: userResponse.data.address
            }
        );
    }
    catch (error){
        console.error("Failed to process Order");
    }
});

app.listen(5005)(
    console.log("Orchestrator Service running on port 50005")
);
    

