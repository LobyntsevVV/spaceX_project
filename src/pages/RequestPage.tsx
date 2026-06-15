import Container from "react-bootstrap/Container";
import Card from "react-bootstrap/Card";
import {
    requestData,
    services
} from "../data/mockData";
function RequestPage() {
    const selectedServices =
        services.slice(0, 2);
    return (
        <Container className="mt-4">
            <h2>
                {requestData.date},
                {" "}
                {requestData.description},
                потребуется ракет:
                {" "}
                {requestData.count}
            </h2>
            {selectedServices.map(service => (
                <Card
                    className="mt-3"
                    key={service.id}
                >
                    <Card.Body>
                        <Card.Title>
                            {service.title}
                        </Card.Title>
                        <Card.Text>
                            Масса: {service.weight}
                        </Card.Text>
                        <Card.Text>
                            Объем: {service.volume}
                        </Card.Text>
                    </Card.Body>
                </Card>
            ))}
        </Container>
    );
}
export default RequestPage;