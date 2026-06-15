import { useParams } from "react-router-dom";
import Card from "react-bootstrap/Card";
import Container from "react-bootstrap/Container";
import { services } from "../data/mockData";
const DEFAULT_IMAGE = "/images/default.jpg";
function ServiceDetailsPage() {
    const { id } = useParams();
    const service =
        services.find(
            item => item.id === Number(id)
        );
    if (!service) {
        return <h2>Услуга не найдена</h2>;
    }
    return (
        <Container
            className="d-flex justify-content-center mt-4"
        >
            <Card
                style={{
                    width: "25rem"
                }}
            >
                <Card.Img
                    variant="top"
                    src={service.image || DEFAULT_IMAGE}
                />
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
        </Container>
    );
}
export default ServiceDetailsPage;